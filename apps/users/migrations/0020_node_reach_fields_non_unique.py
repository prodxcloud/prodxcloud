"""public_ip / hostname / load_balancer on node tables are not unique.

All three describe where a node is REACHED, not what it IS:

  * public_ip     — several nodes behind one NAT gateway or elastic IP share
                    an address;
  * hostname      — the DNS name is what a load balancer answers on, so every
                    node in that pool carries it;
  * load_balancer — a pool is many nodes pointing at one balancer.

`load_balancer` and `custom_domain_name` were never declared unique, so only
the three below change. Dropping a UNIQUE also drops the index behind it, and
these columns are looked up constantly ("which node is at this IP", "what is
behind this balancer"), so each gains a plain non-unique index.

The same change is mirrored in the FastAPI SQLAlchemy models
(`vxcloud_fastapiclient/app/orm/users.py`) — that mirror had NEVER declared
the UNIQUE that Postgres held on instanodebox.public_ip and .hostname, so an
insert that looked valid in the ORM failed at the driver.

APPLYING THIS
-------------
The live database was already changed by
`vxcloud_fastapiclient/scripts/database/migrate_node_reach_fields_non_unique.py`
(constraints dropped, indexes created). So on THIS deployment, record it
without re-running the SQL:

    python manage.py migrate users 0020 --fake

On a fresh database, run it normally — the operations below are the real
thing, and `AddIndex` would collide with the indexes the script already made.
"""

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0019_user_organization_account_id"),
    ]

    operations = [
        migrations.AlterField(
            model_name="instanodebox",
            name="public_ip",
            field=models.CharField(
                blank=True, max_length=255, null=True,
                help_text="Public IP (can duplicate across nodes behind one gateway)",
            ),
        ),
        migrations.AlterField(
            model_name="instanodebox",
            name="hostname",
            field=models.CharField(
                blank=True, max_length=255, null=True,
                help_text="DNS hostname (can duplicate across nodes behind one balancer)",
            ),
        ),
        migrations.AlterField(
            model_name="corenodeprovisioner",
            name="public_ip",
            field=models.CharField(
                blank=True, max_length=255, null=True,
                help_text="Public IP (can duplicate across provisioners)",
            ),
        ),
        # Replacements for the indexes the UNIQUE constraints were providing.
        migrations.AddIndex(
            model_name="instanodebox",
            index=models.Index(fields=["public_ip"], name="ix_instanodebox_public_ip"),
        ),
        migrations.AddIndex(
            model_name="instanodebox",
            index=models.Index(fields=["hostname"], name="ix_instanodebox_hostname"),
        ),
        migrations.AddIndex(
            model_name="instanodebox",
            index=models.Index(fields=["load_balancer"], name="ix_instanodebox_load_balancer"),
        ),
        migrations.AddIndex(
            model_name="corenodeprovisioner",
            index=models.Index(fields=["public_ip"], name="ix_corenodeprov_public_ip"),
        ),
        migrations.AddIndex(
            model_name="corenodeprovisioner",
            index=models.Index(fields=["load_balancer"], name="ix_corenodeprov_load_balancer"),
        ),
    ]
