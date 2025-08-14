import csv
from django.core.management.base import BaseCommand
from core.models import LetraLibras, AmostraLibras  # substitua 'seu_app' pelo nome do seu app

class Command(BaseCommand):
    help = "Importa várias amostras de letras de Libras a partir de CSV"

    def add_arguments(self, parser):
        parser.add_argument('csv_path', type=str, help='Caminho do arquivo CSV')

    def handle(self, *args, **kwargs):
        csv_path = kwargs['csv_path']

        with open(csv_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                label = row['label'].strip()
                pontos = []

                for i in range(21):
                    x = float(row.get(f'x{i}', 0))
                    y = float(row.get(f'y{i}', 0))
                    z = float(row.get(f'z{i}', 0))
                    pontos.append([x, y, z])

                letra_obj, created = LetraLibras.objects.get_or_create(label=label)
                amostra = AmostraLibras.objects.create(letra=letra_obj, pontos=pontos)

                self.stdout.write(f"Criada amostra id {amostra.id} para letra {label}")

        self.stdout.write(self.style.SUCCESS("Importação concluída!"))
