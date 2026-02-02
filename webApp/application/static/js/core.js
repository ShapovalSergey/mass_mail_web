let files;
var target_excel_file;
window.onpageshow = function()
{
    $.ajax({
        url: "/check_auth/",
        type: "POST",
        processData: false,
        contentType: false,
        async: false,
        success: (data) => {
            console.log(data["status"]);
            if (data["status"] == "false")
                {
                    var local = location.pathname.split("/");
                    document.location.href=local[0]+"/login";
                }
        },
        error: (error) => {
        }
    }); 
}

function openFileDialog()
{
    const table_field = document.getElementById('table_field');
    table_field.classList.remove("visible");
    table_field.classList.add("hidden");
    const table = document.getElementById('load_table');
    table.innerHTML="";
    table.classList.remove("visible");
    table.classList.add("hidden");
    const but = document.getElementById('second_button');
    but.classList.remove("visible");
    but.classList.add("hidden");
    const next_button = document.getElementById('next_button');
    next_button.classList.remove("visible");
    next_button.classList.add("hidden");
    const send_button = document.getElementById('send_button');
    send_button.classList.remove("visible");
    send_button.classList.add("hidden");
    const label = document.getElementById('file_name');
    label.innerHTML = "";
    label.classList.remove("visible");
    label.classList.add("hidden");
    let input = document.createElement('input');
    input.type = 'file';
    input.onchange = _ => {
              let file = Array.from(input.files);
              words = file[0].name.split(".");
              if ((words[words.length-1]!="xlsx") && (words[words.length-1]!="xls") && (words[words.length-1]!="xlsm")) alert("Неверный формат файла\nВыберите Excel таблицу");
              else
              {
                target_excel_file = file[0];
                label.innerHTML = file[0].name;
                label.classList.remove("hidden");
                label.classList.add("visible");
                showAdditionalField();
              }
          };
    input.click();
}

function showAdditionalField()
{
    const but = document.getElementById('second_button');
    but.classList.remove("hidden");
    but.classList.add("visible");
}

function openSecFileDialog()
{
    let input = document.createElement('input');
    input.type = 'file';
    input.multiple = "TRUE"
    input.onchange = _ => {
            files = Array.from(input.files);
            for (var i = 0; i<files.length; i++)
            showLoadField(files);
          };
    input.click();
}

function showLoadField(files)
{
    const next_button = document.getElementById('next_button');
    next_button.classList.remove("hidden");
    next_button.classList.add("visible");
    const table_field = document.getElementById('table_field');
    table_field.classList.add("visible");
    table_field.classList.remove("hidden");
    const table = document.getElementById('load_table');
    table.innerHTML = "";
    table.classList.remove("hidden");
    table.classList.add("visible");
    const element = document.createElement("tr");
    table.appendChild(element);
    const element1 = document.createElement("th");
    element1.style = "width: 70%;";
    element1.innerHTML = "Название файла";
    const element2 = document.createElement("th");
    element2.style = "width: 30%;";
    element2.innerHTML = "Статус";
    element.appendChild(element1);
    element.appendChild(element2);
    table.appendChild(element);
    for (var i = 0; i < files.length; i++)
    {
        const row =  document.createElement("tr");
        const cell_name =  document.createElement("td");
        const cell_status =  document.createElement("td");
        const progressbar = document.createElement("progress");
        progressbar.classList.add("progbar");
        cell_status.style.padding = "10px 50px";
        progressbar.value = "0";
        progressbar.max = "100";
        progressbar.style = "--value: 0; --max: 100;";
        cell_name.innerHTML = files[i].name;
        cell_status.appendChild(progressbar);
        row.appendChild(cell_name);
        row.appendChild(cell_status);
        table.appendChild(row);
    }

}

function updateProgressBar(progressbar)
{
    progressbar.style = "--value: 100; --max: 100;";
}

function loadFiles()
{
    const send_button = document.getElementById('send_button');
    send_button.classList.add("hidden");
    send_button.classList.remove("visible");
    progressbars = document.getElementsByClassName("progbar");
    $.ajax({
      url: "/deletefiles/",
      type: "POST",
      processData: false,
      contentType: false,
      async: false,
      success: (data) => {
          console.log("all files deleted");
      },
      error: (error) => {
          console.log("error");
      }
  }); 
    for (var i = 0; i < files.length; i++)
    {
        file = files[i];
                let formData = new FormData();
                formData.append('file', file);
                formData.append('name', files[i].name);
                formData.append('id', i);
            
        $.ajax({
            url: "/savefile/",
            type: "POST",
            processData: false,
            contentType: false,
            async: true,
            data:formData,
            success: (data) => {
                updateProgressBar(progressbars[data["id"]]);
            },
            error: (error) => {
                console.log("error");
            }
        });      
    }   
            const next_button = document.getElementById('next_button');
            next_button.classList.add("hidden");
            next_button.classList.remove("visible");
            send_button.classList.remove("hidden");
            send_button.classList.add("visible");

}

function showSendButton()
{
    const next_button = document.getElementById('next_button');
    const send_button = document.getElementById('next_button');
    next_button.classList.add("hidden");
    next_button.classList.remove("visible");
    send_button.classList.remove("hidden");
    send_button.classList.add("visible");
}

function sendMails()
{
    const file_name = document.getElementById('file_name');
    const table_field = document.getElementById('table_field');
    const load_table = document.getElementById('load_table');
    load_table.innerHTML="";
    const element = document.createElement("tr");
    load_table.appendChild(element);
    const element1 = document.createElement("th");
    element1.style = "width: 100%;";
    element1.innerHTML = "Логи";
    element.appendChild(element1);
    load_table.appendChild(element);

    const chatSocket = new WebSocket("ws://" + window.location.host + "/");
    chatSocket.onopen = function (e) {
      console.log("The connection was setup successfully !");
    };
    chatSocket.onclose = function (e) {
      console.log("Something unexpected happened !");
    };
    
    chatSocket.onmessage = function (e) {
      const data = JSON.parse(e.data);
      const row =  document.createElement("tr");
      const cell_info =  document.createElement("td");
      cell_info.innerHTML = data['data'];
      row.appendChild(cell_info);
      load_table.appendChild(row);
      table_field.scrollTop = table_field.scrollHeight;
    };
    let formData = new FormData();
    formData.append('file', target_excel_file);
    formData.append('name', target_excel_file.name);
    $.ajax({
        url: "/sendmails/",
        type: "POST",
        processData: false,
        contentType: false,
        async: true,
        data:formData,
        success: (data) => {
            console.log("success");
            file_name.innerHTML = "Отправка завершена!";
            file_name.classList.add("visible");
            file_name.classList.remove("hidden");
        },
        error: (data) => {
            load_table.classList.add("hidden");
            load_table.classList.remove("visible");
            alert(data.responseJSON.error);
        }
    });      

    const next_button = document.getElementById('next_button');
    next_button.classList.remove("visible");
    next_button.classList.add("hidden");
    const send_button = document.getElementById('send_button');
    send_button.classList.remove("visible");
    send_button.classList.add("hidden");
    const second_button = document.getElementById('second_button');
    second_button.classList.remove("visible");
    second_button.classList.add("hidden");
    file_name.classList.remove("visible");
    file_name.classList.add("hidden");
}

var open1 = true;

function menuButton()
{
    var icon = document.getElementById('menu_icon');
    var field = document.getElementById('menu_field');
    if(open1) 
    {
        icon.className = 'menu_icon rotated_90';  
        field.className = 'menu_field menu_close';
    }
    else 
    {
        icon.className = 'menu_icon rotated_0';
        field.className = 'menu_field menu_open'; 
    }
    open1 = !open1;
}

function gotoexit()
{
    $.ajax({
        url: "/logout/",
        type: "POST",
        processData: false,
        contentType: false,
        async: false,
        success: (data) => {
        },
        error: (data) => {
        }
    });      
    var local = location.pathname.split("/");
    document.location.href=local[0]+"/login";
}

function gotomain()
{
    var local = location.pathname.split("/");
    document.location.href=local[0]+"/main";
}

function gotohistory()
{
    var local = location.pathname.split("/");
    document.location.href=local[0]+"/history";
}