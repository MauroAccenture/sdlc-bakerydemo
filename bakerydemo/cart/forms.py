from django import forms

from bakerydemo.payments import provider_choices

ADDRESS_FIELDS = (
    "first_name",
    "last_name",
    "address_line1",
    "city",
    "postal_code",
    "country",
)

BILLING_FIELDS = (
    "first_name",
    "last_name",
    "email",
    "address_line1",
    "city",
    "postal_code",
    "country",
)


class CheckoutForm(forms.Form):
    billing_first_name = forms.CharField(label="First name", max_length=100)
    billing_last_name = forms.CharField(label="Last name", max_length=100)
    billing_email = forms.EmailField(label="Email")
    billing_address_line1 = forms.CharField(label="Address", max_length=200)
    billing_city = forms.CharField(label="City", max_length=100)
    billing_postal_code = forms.CharField(label="Postal code", max_length=20)
    billing_country = forms.CharField(label="Country", max_length=100)

    same_as_billing = forms.BooleanField(
        required=False, label="Delivery address is the same as billing"
    )

    delivery_first_name = forms.CharField(
        label="First name", max_length=100, required=False
    )
    delivery_last_name = forms.CharField(
        label="Last name", max_length=100, required=False
    )
    delivery_address_line1 = forms.CharField(
        label="Address", max_length=200, required=False
    )
    delivery_city = forms.CharField(label="City", max_length=100, required=False)
    delivery_postal_code = forms.CharField(
        label="Postal code", max_length=20, required=False
    )
    delivery_country = forms.CharField(label="Country", max_length=100, required=False)

    payment_method = forms.ChoiceField(
        label="Payment method",
        choices=[],
        widget=forms.RadioSelect,
        initial="paypal",
    )

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.fields["payment_method"].choices = provider_choices()

    @property
    def billing_fields(self) -> list:
        return [self[f"billing_{name}"] for name in BILLING_FIELDS]

    @property
    def delivery_fields(self) -> list:
        return [self[f"delivery_{name}"] for name in ADDRESS_FIELDS]

    def clean(self) -> dict:
        cleaned_data = super().clean()
        if cleaned_data.get("same_as_billing"):
            for name in ADDRESS_FIELDS:
                self.errors.pop(f"delivery_{name}", None)
                cleaned_data[f"delivery_{name}"] = cleaned_data.get(
                    f"billing_{name}", ""
                )
        else:
            for name in ADDRESS_FIELDS:
                field_name = f"delivery_{name}"
                if field_name in self.errors:
                    continue
                if not cleaned_data.get(field_name):
                    self.add_error(field_name, "This field is required.")
        return cleaned_data

    def full_clean(self) -> None:
        super().full_clean()
        if self.is_bound:
            for name in self.errors:
                if name in self.fields:
                    attrs = self.fields[name].widget.attrs
                    attrs["aria-describedby"] = f"id_{name}_error"
                    attrs["aria-invalid"] = "true"
