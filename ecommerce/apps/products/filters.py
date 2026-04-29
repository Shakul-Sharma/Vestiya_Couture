import django_filters
from django import forms
from .models import Product, Category, Color, Size


class ProductFilter(django_filters.FilterSet):
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(is_active=True),
        to_field_name='slug',
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-select form-select-sm'}),
    )
    min_price = django_filters.NumberFilter(
        field_name='price', lookup_expr='gte',
        widget=forms.NumberInput(attrs={'placeholder': 'Min ₹', 'class': 'form-control form-control-sm'}),
    )
    max_price = django_filters.NumberFilter(
        field_name='price', lookup_expr='lte',
        widget=forms.NumberInput(attrs={'placeholder': 'Max ₹', 'class': 'form-control form-control-sm'}),
    )
    size = django_filters.ModelMultipleChoiceFilter(
        queryset=Size.objects.all(),
        field_name='variants__size',
        to_field_name='name',
        widget=forms.CheckboxSelectMultiple,
        label='Size',
    )
    color = django_filters.ModelMultipleChoiceFilter(
        queryset=Color.objects.all(),
        field_name='variants__color',
        widget=forms.CheckboxSelectMultiple,
        label='Color',
    )
    gender = django_filters.ChoiceFilter(
        choices=[('', 'All')] + Product.GENDER_CHOICES,
        empty_label=None,
    )
    search = django_filters.CharFilter(
        method='filter_search',
        widget=forms.TextInput(attrs={'placeholder': 'Search products...', 'class': 'form-control'}),
    )

    class Meta:
        model = Product
        fields = ['category', 'gender', 'min_price', 'max_price', 'size', 'color', 'search']

    def filter_search(self, queryset, name, value):
        from django.db.models import Q
        return queryset.filter(
            Q(name__icontains=value) | Q(description__icontains=value) | Q(category__name__icontains=value)
        )
