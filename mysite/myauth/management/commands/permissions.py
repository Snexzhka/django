from django.contrib.auth.models import User, Group, Permission
from django.core.management import BaseCommand


class Command(BaseCommand):
    def handle(self, *args, **options):
        user = User.objects.get(pk=4)
        user1 = User.objects.get(username="snezhka")
        user2 = User.objects.get(pk=7)
        group, created = Group.objects.get_or_create(name="products_manager")
        group1, created = Group.objects.get_or_create(name="profile_manager")
        permission_create_product = Permission.objects.get(codename="add_product")
        permission_view_order = Permission.objects.get(codename="view_order")
        permission_view_profile = Permission.objects.get(codename="view_profile")
        permission_change_product = Permission.objects.get(codename="change_product")

        group.permissions.add(permission_create_product)
        group1.permissions.add(permission_view_profile)
        user.groups.add(group)
        user1.user_permissions.add(permission_view_order)
        user1.groups.add(group1)
        user2.user_permissions.add(permission_change_product)
        user1.user_permissions.add(permission_change_product)

        group.save()
        user1.save()
