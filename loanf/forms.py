from django import forms
import requests

class MemberForm(forms.Form):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    phone_number = forms.CharField(max_length=15)
    is_active = forms.BooleanField(required=False, initial=True)




class LoanForm(forms.Form):
    INTEREST_METHODS = (
        ('Reducing', 'Reducing Balance(12%)'),
        ('Flat', 'Flat Rate(10%)'),
        ('Balloon', 'Balloon Payment(11%)'),
        ('Constant', 'Constant Repayment (EMI)(10.5%)'),   
        ('Simple', 'Simple Interest(9%)'),               
        ('Compound', 'Compound Interest(8%)'),           
    )

    STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Closed', 'Closed'),
    )

    member = forms.TypedChoiceField(choices=[], label='Select Member', coerce=int)

    principal_amount = forms.DecimalField(max_digits=12, decimal_places=2)
    balance = forms.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = forms.DecimalField(max_digits=5, decimal_places=2)
    interest_method = forms.ChoiceField(choices=INTEREST_METHODS)
    loan_term_months = forms.IntegerField(min_value=1)
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    # end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    status = forms.ChoiceField(choices=STATUS_CHOICES)

    def __init__(self, *args, **kwargs):
        BASE_URL = "http://127.0.0.1:8001"
        super().__init__(*args, **kwargs)
        try:
            response = requests.get(f"{BASE_URL}/api/member/")
            if response.status_code == 200:
                members = response.json()
            
                self.fields['member'].choices = [(m['id'], f"{m['member_id']} -{m['first_name']} {m['last_name']}") for m in members]
            else:
                self.fields['member'].choices = []
        except Exception as e:
            print("Error loading members:", e)
            self.fields['member'].choices = []

class LoanInterestForm(forms.Form):
    loan_id = forms.IntegerField()
    month = forms.DateField()
    interest_amount = forms.DecimalField(max_digits=12, decimal_places=2)
    principal_component = forms.DecimalField(max_digits=12, decimal_places=2)
    monthly_due = forms.DecimalField(max_digits=12, decimal_places=2, label="Monthly Due") 
    interest_rate = forms.DecimalField(max_digits=5, decimal_places=2)
    method = forms.CharField(max_length=10)

   
    # def __init__(self, *args, **kwargs):
    #     BASE_URL = "http://127.0.0.1:8001"
    #     super().__init__(*args, **kwargs)
    #     try:
    #         response = requests.get(f"{BASE_URL}/api/member/")
    #         if response.status_code == 200:
    #             members = response.json()
            
    #             self.fields['member'].choices = [(m['id'], f"{m['first_name']} {m['last_name']}") for m in members]
    #         else:
    #             self.fields['member'].choices = []
    #     except Exception as e:
    #         print("Error loading members:", e)
    #         self.fields['member'].choices = []