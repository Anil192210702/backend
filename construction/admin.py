from django.contrib import admin
from .models import Project, PackageMaterialRate


class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'state',
        'city',
        'package',
        'built_up_area',
        'base_total_cost',
        'optimized_total_cost',
        'created_at'
    )

    readonly_fields = (
        'base_total_cost',
        'optimized_total_cost',
        'created_at'
    )


class PackageMaterialRateAdmin(admin.ModelAdmin):
    list_display = ('package',)


admin.site.register(Project, ProjectAdmin)
admin.site.register(PackageMaterialRate, PackageMaterialRateAdmin)