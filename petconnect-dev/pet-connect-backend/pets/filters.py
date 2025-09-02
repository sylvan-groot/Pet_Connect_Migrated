from django_filters import rest_framework as filters
from pets.apiModels.models import Pet


class PetFilter(filters.FilterSet):
    weightMin = filters.NumberFilter(field_name="weight", lookup_expr="gte")
    weightMax = filters.NumberFilter(field_name="weight", lookup_expr="lte")
    ageMin = filters.NumberFilter(field_name="age", lookup_expr="gte")
    ageMax = filters.NumberFilter(field_name="age", lookup_expr="lte")
    compatibility = filters.CharFilter(field_name="compatibility", lookup_expr="icontains")
    health = filters.CharFilter(field_name="health", lookup_expr="icontains")
    personality = filters.CharFilter(field_name="personality", lookup_expr="icontains")
    adoptionCenter = filters.NumberFilter(field_name="center_id")

    class Meta:
        model = Pet
        fields = [
            'species', 'breed', 'gender', 'adoption_status', 'size', 'color', 'center_id'
        ]
