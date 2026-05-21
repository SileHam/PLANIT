from django import forms

from .models import Evenement, Inscription


class EvenementForm(forms.ModelForm):
    class Meta:
        model = Evenement
        fields = [
            "titre",
            "description",
            "categorie",
            "date_debut",
            "date_fin",
            "lieu",
            "capacite_max",
            "est_public",
            "banniere",
            "statut",
        ]
        widgets = {
            "titre": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "categorie": forms.TextInput(attrs={"class": "form-control"}),
            "date_debut": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "date_fin": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "lieu": forms.TextInput(attrs={"class": "form-control"}),
            "capacite_max": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "est_public": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "banniere": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "statut": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["date_debut"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["date_fin"].input_formats = ["%Y-%m-%dT%H:%M"]

    def clean(self):
        cleaned = super().clean()
        date_debut = cleaned.get("date_debut")
        date_fin = cleaned.get("date_fin")
        capacite_max = cleaned.get("capacite_max")

        if date_debut and date_fin and date_fin <= date_debut:
            raise forms.ValidationError("La date de fin doit etre apres la date de debut.")
        if capacite_max is not None and capacite_max <= 0:
            raise forms.ValidationError("La capacite doit etre superieure a zero.")
        return cleaned


class InscriptionForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = ["notes"]
        widgets = {
            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Notes ou besoins particuliers (optionnel)",
                }
            )
        }
