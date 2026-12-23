from django.contrib import admin
from .models import UserRegistration, BrandAccount
admin.site.register(UserRegistration)



from django.contrib import admin, messages
from django.core.mail import send_mail
from django.conf import settings
from django.db import transaction

from .models import BrandAccount


@admin.register(BrandAccount)
class BrandAccountAdmin(admin.ModelAdmin):

    list_display = (
        'brand_name',
        'official_email',
        'approval_status',
        'registered_on'
    )

    list_filter = ('approval_status',)

    search_fields = (
        'brand_name',
        'official_email'
    )

    readonly_fields = ('registered_on',)

    def save_model(self, request, obj, form, change):

        old_status = None

        # Check the previous approval status
        if change:
            old_obj = BrandAccount.objects.get(pk=obj.pk)
            old_status = old_obj.approval_status

        # Save the updated brand
        super().save_model(request, obj, form, change)

        # Send email only when status changes to Approved
        if (
            obj.approval_status == 'Approved'
            and old_status != 'Approved'
        ):

            subject = "Your Brand Account Has Been Approved!"

            message = f"""
Hello {obj.brand_name},

Congratulations!

Your brand registration for {obj.brand_name} has been approved
by the administrator.

You can now log in to your brand account and access your
Brand Dashboard.

Login Email: {obj.official_email}

Thank you for choosing our Cosmetics Platform.

Best Regards,
Cosmetics Platform Team
"""

            # Send email after the database transaction commits
            transaction.on_commit(
                lambda: send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [obj.official_email],
                    fail_silently=False
                )
            )

            messages.success(
                request,
                f"Brand approved successfully. Approval email scheduled for {obj.official_email}."
            )
