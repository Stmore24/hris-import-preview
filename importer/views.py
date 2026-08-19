from django.shortcuts import render

from .services import analyze_hris_csv


def upload_csv(request):
    context = {}
    if request.method == "POST":
        uploaded_file = request.FILES.get("csv_file")

        if not uploaded_file:
            context["error"] = "Please select a CSV file."

        elif not uploaded_file.name.lower().endswith(".csv"):
            context["error"] = "Please upload a CSV file."

        elif uploaded_file.size == 0:
            context["error"] = "The uploaded CSV file is empty."

        else:
            try:
                result = analyze_hris_csv(
                    uploaded_file.read()
                )

                context["result"] = result

            except ValueError as exc:
                context["error"] = str(exc)

            except Exception:
                context["error"] = (
                    "Unable to process this file. "
                    "Please make sure it is a valid HRIS CSV."
                )

    return render(
        request,
        "importer/upload.html",
        context,
    )