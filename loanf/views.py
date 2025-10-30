from django.shortcuts import render, redirect, get_object_or_404
from .forms import LoanForm, MemberForm
from datetime import date
from django.core.paginator import Paginator
from loanf.api_request import*
from django.conf import settings
from decimal import Decimal
from datetime import date, datetime
from django.http import HttpResponse
import openpyxl
from io import BytesIO

from openpyxl.styles import Alignment, Font

BASE_URL=settings.BASE_URL


# ---------- Home ----------
def home(request):
    return render(request, 'loanf/home.html')


# ---------- Member CRUD ----------
MEMBER=[]
def member_list(request):
    endpoint = "/api/member/"
    api_response = get(BASE_URL, endpoint)
    if api_response.status_code == 200:
        data = api_response.json()
        paginator = Paginator(data, 2)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
    else:    
       paginator = Paginator(MEMBER, 1) 
       page_number = request.GET.get('page')
       page_obj = paginator.get_page(page_number)
    return render(request, 'loanf/member_list.html',{'page_obj':page_obj})



def member_create(request):
    if request.method == 'GET':
        form = MemberForm()
        return render(request, 'loanf/member_form.html', {'form': form})

    elif request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            endpoint = "/api/member/create/"
            api_response = create(BASE_URL, endpoint, data)
            if api_response.status_code == 201:
                return redirect('member_list')
            else:
                return render(request, 'loanf/member_form.html', {
                    'form': form,
                    'error': f"API failed to save data. Status code: {api_response.status_code}"
                })
        else:
            return render(request, 'loanf/member_form.html', {
                'form': form,
                'error': 'Please correct the errors below.'
            })
        
def member_update(request, pk):
    if request.method == 'GET':
        
        response = fetch_particular_data(BASE_URL, f"/api/member/{pk}/")
        if response.status_code == 200:
            data = response.json()
            form = MemberForm(initial=data) 
            return render(request, 'loanf/member_form.html', {'form': form})
        else:
            return redirect('member_list')
                    
    elif request.method == 'POST':
        form = MemberForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            endpoint = f"/api/member/update/{pk}/"
            api_response =update(BASE_URL, endpoint, data=data)
            print(api_response)
            if api_response.status_code in [200, 201]:
                  
                return redirect('member_list')
            else:
                return render(request, 'loanf/member_form.html', {
                    'form': form,
                    'error': f"API failed to save data. Status code: {api_response.status_code}"
                })
        else:
            return render(request, 'loanf/member_form.html', {
                'form': form,
                'error': 'Please correct the errors below.'
            })
    
      
def  member_delete(request, pk):
    endpoint = f"/api/member/delete/{pk}/"
    api_response = delete(BASE_URL, endpoint)  

    
    if api_response.status_code == 204:  
        return redirect('member_list')
    else:
        
        return redirect('member_list')    




# ---------- Loan CRUD ----------
LOAN=[]
FIXED_INTEREST_RATES = {
    "Flat": 10,
    "Reducing": 12,
    "Simple": 9,
    "Compound": 8,
    "Balloon": 11,
    "Constant": 10.5,
}

def loan_list(request):
    endpoint = "/api/loan/"
    api_response = get(BASE_URL, endpoint)
    if api_response.status_code == 200:
        data = api_response.json()
        paginator = Paginator(data, 5)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
    else:    
       paginator = Paginator(LOAN, 1) 
       page_number = request.GET.get('page')
       page_obj = paginator.get_page(page_number)
    return render(request, 'loanf/loan_list.html',{'page_obj':page_obj})


# def loan_create(request):
#    if request.method == 'GET':
#         form = LoanForm()
#         return render(request, 'loanf/loan_form.html', {'form': form})

#    elif request.method == 'POST':
#        form = LoanForm(request.POST)
#        if form.is_valid():
#             data = form.cleaned_data
#             data['member'] = {"id": int(data['member'])}

#             for key, value in data.items():
#                 if isinstance(value, Decimal):
#                     data[key] = float(value)
#                 elif isinstance(value, (date, datetime)):
#                     data[key] = value.isoformat()
#             endpoint = "/api/loan/create/"
#             api_response = create(BASE_URL, endpoint, data)
#             if api_response.status_code in [200, 201]:
#                 return redirect('loan_list')
#             else:
#                 print("API error response:", api_response.status_code, api_response.text)
#                 return render(request, 'loanf/loan_form.html', {
#                     'form': form,
#                     'error': f"API failed to save data. Status code: {api_response.status_code}"
#                     })
#    else:
#         return render(request, 'loanf/loan_form.html', {
#               'form': form,
#                'error': 'Please correct the errors below.'
#            })

#    return render(request, 'loanf/loan_form.html', {'form': LoanForm()})


def loan_create(request):
    if request.method == 'GET':
        form = LoanForm()
        return render(request, 'loanf/loan_form.html', {'form': form})

    elif request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            data['member'] = {"id": int(data['member'])}

            # 🔹 Step 2A: Automatically apply interest rate
            interest_method = data.get('interest_method')
            if interest_method in FIXED_INTEREST_RATES:
                data['interest_rate'] = FIXED_INTEREST_RATES[interest_method]

            # 🔹 Step 2B: Convert Decimal/Date values
            for key, value in data.items():
                if isinstance(value, Decimal):
                    data[key] = float(value)
                elif isinstance(value, (date, datetime)):
                    data[key] = value.isoformat()

            endpoint = "/api/loan/create/"
            api_response = create(BASE_URL, endpoint, data)

            if api_response.status_code in [200, 201]:
                return redirect('loan_list')
            else:
                print("API error response:", api_response.status_code, api_response.text)
                return render(
                    request,
                    'loanf/loan_form.html',
                    {
                        'form': form,
                        'error': f"API failed to save data. Status code: {api_response.status_code}"
                    },
                )
        else:
            return render(
                request,
                'loanf/loan_form.html',
                {'form': form, 'error': 'Please correct the errors below.'},
            )

    return render(request, 'loanf/loan_form.html', {'form': LoanForm()})

# def loan_update(request, pk):
#     if request.method == 'GET':
#         response = fetch_particular_data(BASE_URL, f"/api/loan/{pk}/")
#         if response.status_code == 200:
#             data = response.json()
#             form = LoanForm(initial=data)
#             return render(request, 'loanf/loan_form.html', {'form': form})
#         else:
#             return redirect('loan_list')

#     elif request.method == 'POST':
#         form = LoanForm(request.POST)
#         if form.is_valid():
#             data = form.cleaned_data

            
#             data['member'] = {"id": int(data['member'])}

            
#             for key, value in data.items():
#                 if isinstance(value, Decimal):
#                     data[key] = float(value)
#                 elif isinstance(value, (date, datetime)):
#                     data[key] = value.isoformat()
            
#             endpoint = f"/api/loan/update/{pk}/"
#             api_response = update(BASE_URL, endpoint, data)

#             if api_response.status_code in [200, 201]:
#                 return redirect('loan_list')
#             else:
#                 return render(request, 'loanf/loan_form.html', {
#                     'form': form,
#                     'error': f"API failed to save data. Status code: {api_response.status_code}"
#                 })
#         else:
#             return render(request, 'loanf/loan_form.html', {
#                 'form': form,
#                 'error': 'Please correct the errors below.'
#             })


def loan_update(request, pk):
    if request.method == 'GET':
        response = fetch_particular_data(BASE_URL, f"/api/loan/{pk}/")
        if response.status_code == 200:
            data = response.json()
            form = LoanForm(initial=data)
            return render(request, 'loanf/loan_form.html', {'form': form})
        else:
            return redirect('loan_list')

    elif request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            data['member'] = {"id": int(data['member'])}

            
            interest_method = data.get('interest_method')
            if interest_method in FIXED_INTEREST_RATES:
                data['interest_rate'] = FIXED_INTEREST_RATES[interest_method]

           
            for key, value in data.items():
                if isinstance(value, Decimal):
                    data[key] = float(value)
                elif isinstance(value, (date, datetime)):
                    data[key] = value.isoformat()

            
            endpoint = f"/api/loan/update/{pk}/"
            api_response = update(BASE_URL, endpoint, data)

            if api_response.status_code in [200, 201]:
                return redirect('loan_list')
            else:
                return render(request, 'loanf/loan_form.html', {
                    'form': form,
                    'error': f"API failed to save data. Status code: {api_response.status_code}"
                })
        else:
            return render(request, 'loanf/loan_form.html', {
                'form': form,
                'error': 'Please correct the errors below.'
            })



def loan_delete(request, pk):
    endpoint = f"/api/loan/delete/{pk}/"
    api_response = delete(BASE_URL, endpoint)  

    
    if api_response.status_code == 204:  
        return redirect('loan_list')
    else:
        
        return redirect('loan_list')



    
def loan_schedule(request, pk):
   
    loan_endpoint = f"/api/loan/{pk}/"
    schedule_endpoint = f"/api/loan/{pk}/schedule/"  
    
    loan_response = fetch_particular_data(BASE_URL, loan_endpoint)
    schedule_response = fetch_particular_data(BASE_URL, schedule_endpoint)
    
    print(f"Loan response status: {loan_response.status_code}")
    print(f"Schedule response status: {schedule_response.status_code}")
    
    if loan_response.status_code == 200:
        loan_data = loan_response.json()
    else:
        loan_data = {}
    
    if schedule_response.status_code == 200:
        schedule_data = schedule_response.json()
        print(f"Schedule data: {schedule_data}")
    else:
        schedule_data = []
        print("No schedule data found")
    
    context = {
        'loan': loan_data,
        'schedule': schedule_data,
    }
    return render(request, 'loanf/loan_schedule.html', context)

# # ---------- Interest Calculation ----------

INTEREST = []  

def interest_list(request):
    endpoint = '/api/loaninterest/'
    api_response = requests.get(BASE_URL + endpoint)

    data = []
    if api_response.status_code == 200:
        data = api_response.json()
        if isinstance(data, dict) and "results" in data:
            data = data["results"]

     
        member_id = request.GET.get('member')
        if member_id:
            data = [i for i in data if str(i['loan']['member']['member_id']) == str(member_id)]

        method = request.GET.get('method')
        if method:
            data = [i for i in data if i['method'] == method]

        month = request.GET.get('month')
        year = request.GET.get('year')
        if month and year:
            data = [
                i for i in data
                if str(i['month'].split('-')[0]) == str(year)
                and str(i['month'].split('-')[1]) == str(month)
            ]

    paginator = Paginator(data or INTEREST, 5)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    
    params = request.GET.copy()
    if 'page' in params:
        params.pop('page')

    context = {
        'page_obj': page_obj,
        'params': params,  
        'request': request,
    }
    return render(request, 'loanf/interest_list.html', context)

def download_schedule_excel(request, pk):
    BASE_URL = "http://127.0.0.1:8001"

    
    schedule_api = f"{BASE_URL}/api/loan/{pk}/schedule/"
    response = requests.get(schedule_api)
    if response.status_code != 200:
        return HttpResponse(f"Failed to get loan schedule. Status code: {response.status_code}", status=400)
    data = response.json()

    
    member_id = ""
    loan_name = f"Loan {pk}"

    
    try:
        loan_api = f"{BASE_URL}/api/loan/{pk}/"
        loan_response = requests.get(loan_api)
        if loan_response.status_code == 200:
            loan_data = loan_response.json()
            
            member_data = loan_data.get("member", {})
            if isinstance(member_data, dict):
                member_id = member_data.get("member_id", "")
            else:
               
                member_api = f"{BASE_URL}/api/member/{loan_data.get('member')}/"
                member_response = requests.get(member_api)
                if member_response.status_code == 200:
                    member_id = member_response.json().get("member_id", "")
            loan_name = loan_data.get("member_display", loan_name)
    except Exception as e:
        print("Error fetching member_id:", e)

    
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Loan Schedule"

    if member_id and member_id not in loan_name:
      title_text = f"Schedule for {member_id} - {loan_name}"
    else:
     title_text = f"Schedule for {loan_name}"
    sheet.merge_cells("A1:E1")
    sheet["A1"] = f"Schedule for {member_id}"
    sheet["A1"].alignment = Alignment(horizontal="center", vertical="center")
    sheet["A1"].font = Font(size=14, bold=True)

    
    sheet.append(["Month", "Interest Amount", "Principal Component", "Interest Rate", "Method"])
    header_row = sheet[2]
    for cell in header_row:
        cell.font = Font(bold=True)

    
    for s in data:
        sheet.append([
            s.get("month"),
            float(s.get("interest_amount", 0)),
            float(s.get("principal_component", 0)),
            f"{s.get('interest_rate', 0)}%",
            s.get("method")
        ])

   
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    response = HttpResponse(
        output,
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=loan_schedule_{pk}.xlsx'
    return response
