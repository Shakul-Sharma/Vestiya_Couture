from django import forms
from .models import Order
from apps.users.models import Address


def _widget(placeholder='', type='text'):
    attrs = {'class': 'form-control', 'placeholder': placeholder}
    if type != 'text':
        attrs['type'] = type
    return forms.TextInput(attrs=attrs)


class CheckoutForm(forms.Form):
    address = forms.ModelChoiceField(
        queryset=Address.objects.none(),
        required=False,
        label='Saved Address',
        widget=forms.RadioSelect,
    )
    full_name = forms.CharField(max_length=200, required=False,
        widget=_widget('Full name'))
    phone = forms.CharField(max_length=15, required=False,
        widget=_widget('Phone number'))
    address_line1 = forms.CharField(max_length=300, required=False,
        widget=_widget('House no., street, area'))
    address_line2 = forms.CharField(max_length=300, required=False,
        widget=_widget('Landmark, locality (optional)'))
    city = forms.CharField(max_length=100, required=False,
        widget=_widget('City'))
    state = forms.CharField(max_length=100, required=False,
        widget=_widget('State'))
    pincode = forms.CharField(max_length=10, required=False,
        widget=_widget('Pincode'))
    save_address = forms.BooleanField(required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
    payment_method = forms.ChoiceField(
        choices=Order.PAYMENT_CHOICES,
        initial='cod',
        widget=forms.RadioSelect,
    )

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.is_authenticated:
            self.fields['address'].queryset = user.addresses.all()
            default = user.addresses.filter(is_default=True).first()
            if default:
                self.fields['address'].initial = default.pk

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('address'):
            required_fields = ['full_name', 'phone', 'address_line1', 'city', 'state', 'pincode']
            for field in required_fields:
                if not cleaned.get(field):
                    self.add_error(field, 'Required when no saved address is selected.')
        return cleaned
