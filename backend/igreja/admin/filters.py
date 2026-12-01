from django.contrib import admin


class ClerigosListFilter(admin.SimpleListFilter):
    title = "Clérigos"
    parameter_name = "clerigos"

    def lookups(self, request, model_admin):
        return (
            ("com", "Com clérigos"),
            ("sem", "Sem clérigos"),
        )

    def queryset(self, request, queryset):
        if self.value() == "com":
            return queryset.filter(num_clerigos__gt=0)

        if self.value() == "sem":
            return queryset.filter(num_clerigos=0)

        return queryset