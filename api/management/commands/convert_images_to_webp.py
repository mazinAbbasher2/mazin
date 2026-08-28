from django.core.management.base import BaseCommand

from api.models import Project, ProjectImage
from api.utils import image_to_webp, WEBP_QUALITY


class Command(BaseCommand):
    help = "Convert all existing Project/ProjectImage images on disk to WebP to shrink their size."

    def add_arguments(self, parser):
        parser.add_argument(
            "--quality",
            type=int,
            default=WEBP_QUALITY,
            help=f"WebP quality, 1-100 (default: {WEBP_QUALITY}).",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be converted without changing anything.",
        )

    def handle(self, *args, **options):
        quality = options["quality"]
        dry_run = options["dry_run"]

        converted = 0
        skipped = 0
        failed = 0

        for model in (Project, ProjectImage):
            queryset = model.objects.exclude(image="").exclude(image__isnull=True)
            for instance in queryset:
                old_file = instance.image
                old_name = old_file.name

                if not old_name or old_name.lower().endswith(".webp"):
                    skipped += 1
                    continue

                webp_file = image_to_webp(old_file, quality=quality)
                if webp_file is None:
                    self.stdout.write(self.style.WARNING(f"Could not convert: {old_name}"))
                    failed += 1
                    continue

                if not old_file.storage.exists(old_name):
                    self.stdout.write(self.style.WARNING(f"Missing on disk, skipping: {old_name}"))
                    failed += 1
                    continue

                old_size = old_file.size
                new_size = webp_file.size

                if dry_run:
                    self.stdout.write(
                        f"[dry-run] {model.__name__}#{instance.pk}: {old_name} "
                        f"({old_size}B) -> *.webp ({new_size}B)"
                    )
                    converted += 1
                    continue

                storage = old_file.storage
                instance.image.save(webp_file.name, webp_file, save=True)
                storage.delete(old_name)

                self.stdout.write(
                    self.style.SUCCESS(
                        f"{model.__name__}#{instance.pk}: {old_name} ({old_size}B) "
                        f"-> {instance.image.name} ({new_size}B)"
                    )
                )
                converted += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. Converted: {converted}, skipped (already webp): {skipped}, failed: {failed}"
            )
        )
