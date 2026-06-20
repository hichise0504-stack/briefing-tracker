from flask import Flask, render_template, request, redirect, url_for, flash
import database

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

database.init_db()


@app.route("/")
def index():
    sort_by = request.args.get("sort", "event_date")
    companies = database.get_all_companies(sort_by=sort_by)
    stats = database.get_stats()
    return render_template(
        "index.html", companies=companies, stats=stats, current_sort=sort_by
    )


@app.route("/company/new", methods=["GET", "POST"])
def new_company():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        industry = request.form.get("industry", "").strip()
        event_date = request.form.get("event_date", "").strip()
        url = request.form.get("url", "").strip()
        memo = request.form.get("memo", "").strip()
        internship_descriptions = request.form.getlist("internship[]")

        if not name or not industry or not event_date:
            flash("企業名・業界・開催日は必須です", "error")
            return render_template(
                "form.html",
                company=None,
                form_data=request.form,
            )

        database.create_company(
            name, industry, event_date, url, memo, internship_descriptions
        )
        flash(f"「{name}」を登録しました", "success")
        return redirect(url_for("index"))

    return render_template("form.html", company=None, form_data=None)


@app.route("/company/<int:company_id>/edit", methods=["GET", "POST"])
def edit_company(company_id):
    company = database.get_company(company_id)
    if company is None:
        flash("企業が見つかりませんでした", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        industry = request.form.get("industry", "").strip()
        event_date = request.form.get("event_date", "").strip()
        url = request.form.get("url", "").strip()
        memo = request.form.get("memo", "").strip()
        internship_descriptions = request.form.getlist("internship[]")

        if not name or not industry or not event_date:
            flash("企業名・業界・開催日は必須です", "error")
            return render_template(
                "form.html",
                company=company,
                form_data=request.form,
            )

        database.update_company(
            company_id, name, industry, event_date, url, memo, internship_descriptions
        )
        flash(f"「{name}」を更新しました", "success")
        return redirect(url_for("index"))

    return render_template("form.html", company=company, form_data=None)


@app.route("/company/<int:company_id>/delete", methods=["POST"])
def delete_company(company_id):
    company = database.get_company(company_id)
    if company:
        database.delete_company(company_id)
        flash(f"「{company['name']}」を削除しました", "success")
    return redirect(url_for("index"))


@app.route("/company/<int:company_id>")
def view_company(company_id):
    company = database.get_company(company_id)
    if company is None:
        flash("企業が見つかりませんでした", "error")
        return redirect(url_for("index"))
    return render_template("detail.html", company=company)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
