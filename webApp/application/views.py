from django.http import HttpResponse, HttpResponseRedirect,JsonResponse
from django.shortcuts import render, redirect
from django.contrib import auth, messages
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.views.decorators.csrf import csrf_exempt
import json
import glob
import os
import datetime
from application.Core import Core
from django.conf import settings
from .backends import KeycloakConfidentialBackend
from .models import Task, ItemTask, Item, Status
from django.contrib.auth.decorators import login_required
from openpyxl import Workbook
from openpyxl.styles import PatternFill

from io import BytesIO
def keycloak_login(request):

   redirect_url = f"{settings.KEYCLOAK_URL_BASE}realms/{settings.REALM_NAME}/protocol/openid-connect/auth" \
                  f"?client_id={settings.CLIENT_ID}&response_type=code&redirect_uri={settings.KEYCLOAK_REDIRECT}"
   return redirect(redirect_url)

def keycloak_callback(request):
    # Получите токен и информацию о пользователе из запроса
    try:
        code = request.GET['code']
    except Exception:
        return redirect('/login')  # Замените на свой шаблон ошибки

    backend = KeycloakConfidentialBackend()
    data_token = backend.exchange_code_for_token(code)
    if not data_token:
        return redirect('/login')

    # Аутентифицируйте пользователя в Django

    user = backend.authenticate(request, token=data_token)
    if user is not None:
        auth.login(request, user)
        # Пользователь успешно аутентифицирован, теперь вы можете перенаправить его на другую страницу
        return redirect('/')  # Замените на путь, куда вы хотите перенаправить пользователя
    else:
        # Обработка случая, если аутентификация не удалась
        return redirect('/login')

@login_required
def index(request):
    return HttpResponseRedirect('/main') 

@csrf_exempt   
def logout(request):
    if request.method == 'POST':
        auth.logout(request)
        return HttpResponse()

def getListOfTasks(user, year):
    user_tasks = Task.objects.filter(user=user)
    year_user_tasks = []
    for cdt in user_tasks:
        if cdt.send_date.year == int(year):
            elem = {"id": cdt.id, "send_date": cdt.send_date.strftime("%d.%m.%Y")}
            year_user_tasks.append(elem)
    return year_user_tasks

@login_required
def gotoTask(request, task_id):
    cur_task = Task.objects.get(id=task_id)
    if str(cur_task.user) == str(request.user):
        all_items = []
        item_tasks_info = ItemTask.objects.filter(id_task=task_id)
        for iti in item_tasks_info:
            item_info = Item.objects.get(id=iti.id_item.id)
            status = Status.objects.get(id=item_info.status.id).name
            all_items.append({"email": item_info.email, "document_number": item_info.document_number, "dogovor_number": item_info.dogovor_number, "status": status})
        return render(request, "task.html", {"send_date": cur_task.send_date.strftime("%d.%m.%Y"), "task_id": cur_task.id, "all_items": all_items})
    else: 
        return HttpResponseRedirect('/history') 

@login_required
def get_task_list(request):
    year = request.GET.get("year")
    year_user_tasks = getListOfTasks(request.user, year)
    return JsonResponse({"year_user_tasks": year_user_tasks})

@login_required
@csrf_exempt   
def get_excel_file(request):
    task_id = request.GET.get("task_id")
    cur_task = Task.objects.get(id=task_id)
    if str(cur_task.user) == str(request.user):
        wb = Workbook()
        ws = wb.create_sheet(title="Статистика")
        del wb['Sheet']
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['C'].width = 40
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 20
        ws.column_dimensions['F'].width = 50
        ws.append(['Номер договора', 'Номер документа', 'E-MAIL', 'Статус доставки', 'Дата договора', 'Ошибка при доставке'])
        item_tasks_info = ItemTask.objects.filter(id_task=task_id)
        for index, iti in enumerate(item_tasks_info):
            item_info = Item.objects.get(id=iti.id_item.id)
            status = Status.objects.get(id=item_info.status.id).name
            ws.append([item_info.dogovor_number, item_info.document_number, item_info.email, status, item_info.document_date, item_info.reason])
            if status == "Успешно":
                ws['A'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
                ws['B'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
                ws['C'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
                ws['D'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
                ws['E'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
                ws['F'+str(index+2)].fill = PatternFill(start_color='0092D050', fill_type="solid")
            elif status == "Ошибка":
                ws['A'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
                ws['B'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
                ws['C'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
                ws['D'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
                ws['E'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
                ws['F'+str(index+2)].fill = PatternFill(start_color='00F44336', fill_type="solid")
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="stat.xlsx"'
        return response
    
    else: 
        return HttpResponseRedirect('/history')

@login_required
def history(request):
    cur_year = datetime.datetime.now().year
    years_list = []
    start_app_year = 2025
    for i in range (start_app_year, cur_year+1):
        years_list.append(i)
    years_list.reverse()
    year_user_tasks = getListOfTasks(request.user, cur_year)
    return render(request, 'history.html', {"cur_year": cur_year, "years_list": years_list, "year_user_tasks": year_user_tasks})

def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = auth.authenticate(username=username, password=password)

        if user is not None:
            auth.login(request, user)
            return HttpResponseRedirect('/main') 
        else:
            messages.info(request, "invalid credentials")
            return HttpResponseRedirect('/') 
    else:
        return render(request, 'login.html')

@login_required    
def core_show(request):
    return render(request, 'core.html')


@csrf_exempt 
def check_auth(request):
    if request.method == 'POST': 
        response_data = {}
        response_data['status'] = "false"
        if request.user.is_authenticated:
            response_data['status'] = "true"
        return HttpResponse(json.dumps(response_data), content_type="application/json")

@login_required
@csrf_exempt      
def savefile(request):
    if request.method == 'POST': 
        uploaded_file = request.FILES.get('file')
        name= request.POST.get("name") 
        id= request.POST.get("id") 
        response_data = {}
        response_data['id'] = id
        path = default_storage.save('./files/'+request.user.username+'/'+name, ContentFile(uploaded_file.read()))
        uploaded_file.close()   

        return HttpResponse(json.dumps(response_data), content_type="application/json")

@login_required
@csrf_exempt      
def deletefiles(request):
    if request.method == 'POST':
        files = glob.glob('./files/'+request.user.username+'/*')
        for f in files:
            os.remove(f)
        return HttpResponse()

@login_required
@csrf_exempt   
def sendmails(request):
    if request.method == 'POST':
        uploaded_file = request.FILES.get('file')
        name= request.POST.get("name") 
        id= request.POST.get("id") 
        path = default_storage.save('./files/'+request.user.username+'/'+name, ContentFile(uploaded_file.read()))
        uploaded_file.close()  
        new_task = Task(id=Task.objects.order_by('id').last().id+1,user=request.user.username, send_date=datetime.datetime.now())
        new_task.save()
        try:
            core = Core(name, request.user.username, new_task.id, request.user)
            core.start()
        except Exception as e:
            new_task.delete()
            print(e)
            return JsonResponse({"error": str(e)}, status=500)
        if not core.err_status:
            return HttpResponse("OK")
        else:
            new_task.delete()
            return JsonResponse({"error": "Неверный формат excel файла"}, status=500)
        
    





