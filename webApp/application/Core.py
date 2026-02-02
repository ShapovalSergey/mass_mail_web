import time, threading, re
from pandas import read_excel
from exchangelib import Credentials, Account, Message, Configuration, FileAttachment, EWSTimeZone, EWSDateTime
from datetime import datetime
from os import path as p
from openpyxl import Workbook, load_workbook
from application.consumers import Notify
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Task, ItemTask, Item, Status
from .conf import *

class Core():
    def __init__(self, filename, login, task_id, user ):
        self.err_status=""
        self.n = Notify()
        self.connection_id = self.n._get_connection_id()
        self.login = login
        self.task_id = task_id
        self.file_path="./files/"+login+"/" + filename
        self.path = "./files/"+login+"/"
        self.data = read_excel(self.file_path)
        self.orig_wb = load_workbook(self.file_path,data_only=True)
        self.fs = self.orig_wb.active
        self.wb = Workbook()
        self.ws = self.wb.active
        if user.groups.filter(name='alt7-notification').exists():
            self.email_address = alt7_email_address
            self.password = alt7_password
        elif user.groups.filter(name='alt9-notification').exists():
            self.email_address = alt9_email_address
            self.password = alt9_password
        elif user.groups.filter(name='alt2-notification').exists():
            self.email_address = alt2_email_address
            self.password = alt2_password
        self.credentials = Credentials(self.email_address, self.password)
        self.account = Account(self.email_address, credentials=self.credentials, autodiscover=True, config=Configuration(server='server_name'))

    

    def checkStatus(self):
        time.sleep(100)
        tz=EWSTimeZone.localzone()
        t1 = datetime.now()
        today = EWSDateTime(t1.year, t1.month, t1.day, tzinfo=tz)
        all_it = ItemTask.objects.filter(id_task=Task.objects.get(id=self.task_id))
        ids_list = []
        for ait in all_it:
             ids_list.append(ait.id_item.id)
        for item in self.account.inbox.filter(datetime_received__gt=today).order_by('-datetime_received'):
            if str(item.subject).startswith("Не удается доставить:"):
                email = re.split(r'[:>]+',item.text_body.splitlines()[2])[1]
                find_items = Item.objects.filter(email=email, id__in=ids_list)
                for fi in find_items:
                    fi.status = Status.objects.get(name="Ошибка")
                    fi.reason = item.text_body.splitlines()[3]
                    fi.save()
            elif str(item.subject).startswith("Доставлено:"):
                email = re.split(r'[:>]+',item.text_body.splitlines()[2])[1]
                find_items = Item.objects.filter(email=email, id__in=ids_list)
                for fi in find_items:
                    fi.status = Status.objects.get(name="Успешно")
                    fi.save()

    def start(self):
        self.n.connect()
        self.rec()
        self.n.disconnect(close_code=0)
        thread = threading.Thread(target=self.checkStatus(), daemon=True)
        thread.start()

    def check_if_file_exists(self,pdf_file_name, sig_file_name, email):
        try:
            with open(self.path+"/"+pdf_file_name, 'rb') as f:
                self.binary_file_pdf = f.read()
            f.close()
        except FileNotFoundError:
                print("Файл: " + pdf_file_name + ' не найден')
                layer = get_channel_layer()
                async_to_sync(layer.group_send)(self.login, {
                    'type': 'send.message',
                    'data': "Файл: " + pdf_file_name + ' не найден'
                })
                time.sleep(0.5)
                return False
        try:
            with open(self.path+"/"+pdf_file_name, 'rb') as f:
                self.binary_file_sig = f.read()
            f.close()
        except FileNotFoundError:
                print("Файл: " + sig_file_name + ' не найден')
                layer = get_channel_layer()
                async_to_sync(layer.group_send)(self.login, {
                    'type': 'send.message',
                    'data': "Файл: " + sig_file_name + ' не найден'
                })
                time.sleep(0.5)
                return False
        return True


    def rec(self):
        try: 
            layer = get_channel_layer()
            for index, row in self.data.iterrows():
                cell_color = self.fs.cell(column=1, row=index+2)
                bgColor = cell_color.fill.start_color.rgb
                if bgColor!='FF92D050':
                    mails = str(row['E-MAIL']).split("; ")
                    print(mails)
                    for m in mails:
                        to_email = m 
                        message_body = ""
                        subject = "Уведомление о задолженности"
                        pdf_file_name = (str(row['Номер договора'])
                                    + '-'
                                    + str(row['Номер документа'])
                                    + '_1_'
                                    + str(datetime.strptime(str(row['Дата документа']),"%Y-%m-%d %H:%M:%S").strftime('%d-%m-%Y'))
                                    + '_штамп.pdf')
                        sig_file_name = (str(row['Номер договора'])
                                        + '-'
                                        + str(row['Номер документа'])
                                        + '_1_'
                                        + str(datetime.strptime(str(row['Дата документа']),"%Y-%m-%d %H:%M:%S").strftime('%d-%m-%Y'))
                                        + '.pdf.sig')
                        if self.check_if_file_exists(pdf_file_name, sig_file_name, row['E-MAIL']):
                                message = Message(
                                    account=self.account,
                                    folder=self.account.sent,
                                    subject=subject,
                                    body=message_body,
                                    to_recipients=[to_email],
                                    is_delivery_receipt_requested=True
                                )
                                pdf_file = FileAttachment(name=pdf_file_name, content=self.binary_file_pdf)
                                sig_file = FileAttachment(name=sig_file_name, content=self.binary_file_sig)
                                message.attach(pdf_file)
                                message.attach(sig_file)
                                new_item = Item(id=Item.objects.order_by('id').last().id+1,email=to_email, document_number=str(row['Номер договора']), dogovor_number=str(row['Номер документа']), document_date=str(datetime.strptime(str(row['Дата документа']),"%Y-%m-%d %H:%M:%S").strftime('%Y-%m-%d')), status=Status.objects.get(name="Неизвестно"), reason="Нет")
                                new_item.save()
                                new_item_task = ItemTask(id=ItemTask.objects.order_by('id').last().id+1,id_item=new_item, id_task=Task.objects.get(id=self.task_id))
                                new_item_task.save()
                                message.send_and_save()
                                print("Письмо для "
                                    + m
                                    + " отправлено"
                                    )
                                async_to_sync(layer.group_send)(self.login, {
                                    'type': 'send.message',
                                    'data': "Письмо для " + m + " отправлено"
                                })
                                time.sleep(0.5)
                else: 
                    async_to_sync(layer.group_send)(self.login, {
                        'type': 'send.message',
                        'data': str(row['E-MAIL']) + "уже отправлено"
                    })
                    time.sleep(0.5)
        except KeyError:
             self.err_status=True
