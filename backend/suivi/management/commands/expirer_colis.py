from django.core.management.base import BaseCommand

from suivi.services import expirer_colis_en_retard


class Command(BaseCommand):
    help = "Expire automatiquement les colis conservés depuis au moins 15 jours."

    def handle(self, *args, **options):
        nombre = expirer_colis_en_retard()

        self.stdout.write(
            self.style.SUCCESS(
                f"Traitement terminé : {nombre} colis expiré(s)."
            )
        )