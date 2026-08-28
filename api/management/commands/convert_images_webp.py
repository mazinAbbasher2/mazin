"""
Batch-converts existing project/static images to WebP.

Run it any time new PNG/JPEG images land in the media (`projects/`) or app
static (`api/static/`) folders and you want them re-optimized as WebP:

    python manage.py convert_images_webp            # convert + update DB + templates
    python manage.py convert_images_webp --dry-run   # preview only, no writes
    python manage.py convert_images_webp --keep-originals
"""
import os
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageOps

from api.models import Project, ProjectImage

CONVERTIBLE_EXTS = {".png", ".jpg", ".jpeg"}
STATIC_DIR = Path(settings.BASE_DIR) / "api" / "static"
TEMPLATES_DIR = Path(settings.BASE_DIR) / "templates"


def convert_to_webp(src_path: Path, quality: int) -> Path:
    """Save src_path as a sibling .webp file and return its path."""
    dest_path = src_path.with_suffix(".webp")
    with Image.open(src_path) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
            img = img.convert("RGBA")
        else:
            img = img.convert("RGB")
        img.save(dest_path, "WEBP", quality=quality, method=6)
    return dest_path


class Command(BaseCommand):
    help = "Convert existing PNG/JPEG images (DB-tracked project media + app static images) to WebP."

    def add_arguments(self, parser):
        parser.add_argument("--quality", type=int, default=82, help="WebP quality, 1-100 (default: 82)")
        parser.add_argument("--dry-run", action="store_true", help="Show what would happen without changing anything")
        parser.add_argument("--keep-originals", action="store_true", help="Keep the original PNG/JPEG files instead of deleting them")
        parser.add_argument("--skip-static", action="store_true", help="Skip api/static/ images")
        parser.add_argument("--skip-media", action="store_true", help="Skip DB-tracked project images")

    def handle(self, *args, **options):
        quality = options["quality"]
        dry_run = options["dry_run"]
        keep_originals = options["keep_originals"]

        total_before = 0
        total_after = 0
        converted = 0

        if not options["skip_media"]:
            fields = [(p, "image") for p in Project.objects.exclude(image="").exclude(image__isnull=True)]
            fields += [(pi, "image") for pi in ProjectImage.objects.exclude(image="").exclude(image__isnull=True)]

            for instance, field_name in fields:
                field = getattr(instance, field_name)
                src_path = Path(field.path)
                if src_path.suffix.lower() not in CONVERTIBLE_EXTS or not src_path.exists():
                    continue

                before = src_path.stat().st_size
                self.stdout.write(f"[media] {src_path.relative_to(settings.BASE_DIR)}")

                if not dry_run:
                    dest_path = convert_to_webp(src_path, quality)
                    new_name = str(Path(field.name).with_suffix(".webp"))
                    setattr(instance, field_name, new_name)
                    instance.save(update_fields=[field_name])
                    if not keep_originals:
                        src_path.unlink()
                    after = dest_path.stat().st_size
                else:
                    after = before

                total_before += before
                total_after += after
                converted += 1

        if not options["skip_static"]:
            renamed = {}
            for src_path in sorted(STATIC_DIR.iterdir()):
                if src_path.suffix.lower() not in CONVERTIBLE_EXTS:
                    continue

                before = src_path.stat().st_size
                self.stdout.write(f"[static] {src_path.relative_to(settings.BASE_DIR)}")

                if not dry_run:
                    dest_path = convert_to_webp(src_path, quality)
                    renamed[src_path.name] = dest_path.name
                    if not keep_originals:
                        src_path.unlink()
                    after = dest_path.stat().st_size
                else:
                    after = before

                total_before += before
                total_after += after
                converted += 1

            if renamed and not dry_run:
                self._update_template_references(renamed)

        if converted == 0:
            self.stdout.write(self.style.WARNING("No convertible PNG/JPEG images found."))
            return

        verb = "Would convert" if dry_run else "Converted"
        saved = total_before - total_after
        pct = (saved / total_before * 100) if total_before else 0
        self.stdout.write(self.style.SUCCESS(
            f"{verb} {converted} image(s). "
            f"{total_before/1024:.0f} KB -> {total_after/1024:.0f} KB "
            f"({pct:.0f}% smaller)."
        ))

    def _update_template_references(self, renamed: dict):
        for template_path in TEMPLATES_DIR.glob("*.html"):
            text = template_path.read_text(encoding="utf-8")
            updated = text
            for old_name, new_name in renamed.items():
                updated = updated.replace(f"'{old_name}'", f"'{new_name}'")
            if updated != text:
                template_path.write_text(updated, encoding="utf-8")
                self.stdout.write(f"[template] updated references in {template_path.name}")
