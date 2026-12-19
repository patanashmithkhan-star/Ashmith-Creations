from django.db import migrations
from app.core import Settings
from app.db import Database


def install_schema(apps, schema_editor):
    # Reuse the versioned schema and its existing installations without copying data.
    Database(Settings.load()).migrate()


class Migration(migrations.Migration):
    initial = True
    atomic = False
    dependencies = []
    operations = [migrations.RunPython(install_schema)]
