from django.shortcuts import render
from django.http import HttpResponse
from openpyxl import load_workbook, Workbook
import os
import base64
from django.conf import settings
from django.core.files.uploadedfile import InMemoryUploadedFile


def home(request):
    if request.method == "POST":
        # ---- Get form data ----
        fname = request.POST.get("fname", "").upper()
        mname = request.POST.get("mname", "").upper()
        lname = request.POST.get("lname", "").upper()
        suffix = request.POST.get("suffix", "").upper()
        department = request.POST.get("department", "").upper()
        position = request.POST.get("position", "").upper()
        address = request.POST.get("address", "").upper()
        ecname = request.POST.get("ecname", "").upper()
        ecnum = request.POST.get("ecno")

        # ---- Excel file path ----
        excel_dir = os.path.join(settings.MEDIA_ROOT, "excel")
        os.makedirs(excel_dir, exist_ok=True)
        file_path = os.path.join(excel_dir, "regular.xlsx")

        # ---- Auto-create Excel with headers if missing ----
        if not os.path.exists(file_path):
            wb = Workbook()
            ws = wb.active
            ws.title = "Students"

            headers = [
                "FIRST NAME", "MIDDLE NAME", "LAST NAME", "SUFFIX", "FULL NAME", 
                "DEPARTMENT", "POSITION", "ADDRESS", "ECNAME", "ECNO", "PICTURE FILE", "SIGNATURE FILE"
            ]
            ws.append(headers)  # row 1
            wb.save(file_path)
            print(f"✅ Created new Excel file at {file_path}")

        # ---- Load workbook ----
        wb = load_workbook(file_path)
        ws = wb.active

        # ---- Validate duplicate entry ----
        headers = {cell.value: idx + 1 for idx, cell in enumerate(ws[1])}
        fname_col = headers.get("FIRST NAME")
        mname_col = headers.get("MIDDLE NAME")
        lname_col = headers.get("LAST NAME")
        suffix_col = headers.get("SUFFIX")

        is_duplicate = False
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            existing_fname = (row[fname_col - 1].value or "").strip()
            existing_mname = (row[mname_col - 1].value or "").strip()
            existing_lname = (row[lname_col - 1].value or "").strip()
            existing_suffix = (row[suffix_col - 1].value or "").strip()

            if (
                existing_fname == fname and
                existing_mname == mname and
                existing_lname == lname and
                existing_suffix == suffix
            ):

                is_duplicate = True
                break

        if is_duplicate:
            print("Data Duplicated")

            return render(request, 'errormessage.html', {
                'fname': fname, 'lname': lname, 'mname': mname, 'suffix': suffix
            })
        
        else:
            print("No data found!")
            # ---- Save images/signatures inside media/student_uploads ----
            save_dir = os.path.join(settings.MEDIA_ROOT, "student_uploads")
            os.makedirs(save_dir, exist_ok=True)

            base_name = f"{fname} {mname} {lname}"
            picture_file_value = "N/A"
            signature_file_value = "N/A"

            # ---- Save picture ----
            id_picture: InMemoryUploadedFile = request.FILES.get("id_picture")
            if id_picture:
                picture_ext = os.path.splitext(id_picture.name)[1]
                picture_filename = f"{base_name}{picture_ext}"
                picture_path = os.path.join(save_dir, picture_filename)

                with open(picture_path, 'wb+') as dest:
                    for chunk in id_picture.chunks():
                        dest.write(chunk)

                picture_file_value = picture_filename

            # ---- Save signature ----
            signature_data = request.POST.get("signature_data")
            if signature_data:
                try:
                    signature_data = signature_data.split(",")[1]
                    signature_bytes = base64.b64decode(signature_data)
                    signature_filename = f"{base_name}_signature.png"
                    signature_path = os.path.join(save_dir, signature_filename)

                    with open(signature_path, 'wb') as f:
                        f.write(signature_bytes)

                    signature_file_value = signature_filename
                except Exception as e:
                    print("Error saving signature:", e)

            # Build formatted full name
            if mname and mname != ".":
                middle_initial = f"{mname[0]}."
            else:
                middle_initial = ""

            full_name = f"{fname} {middle_initial} {lname} {suffix}".strip()

            # ---- Insert data into Excel ----
            data = {
                "FIRST NAME": fname,
                "MIDDLE NAME": mname,
                "LAST NAME": lname,
                "SUFFIX": suffix if suffix else "",
                "FULL NAME": full_name,   # 👈 New formatted field
                "DEPARTMENT": department,
                "POSITION": position,
                "ADDRESS": address,
                "ECNAME": ecname,
                "ECNO": ecnum,
                "PICTURE FILE": picture_file_value,
                "SIGNATURE FILE": signature_file_value
            }

            next_row = ws.max_row + 1
            for key, value in data.items():
                col = headers.get(key)
                if col:
                    ws.cell(row=next_row, column=col, value=value)

            wb.save(file_path)

            return render(request, 'backhome.html', {
                'fname': fname, 'lname': lname, 'mname': mname
            })

    return render(request, 'home.html')
