from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('viasos', '0001_initial')]

    operations = [
        migrations.AddField(
            model_name='perfil',
            name='public_contacts',
            field=models.BooleanField(default=False),
        ),
    ]
