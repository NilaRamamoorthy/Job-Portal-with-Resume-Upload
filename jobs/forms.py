from django import forms
from .models import Application
from django import forms
class JobSearchForm(forms.Form):
    query = forms.CharField(max_length=100, required=False, label='Search Jobs')

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['resume']
        widgets = {
            'resume': forms.FileInput(attrs={'accept': '.pdf,.doc,.docx'}),
        }
