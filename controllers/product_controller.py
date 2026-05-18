
import os

from flask import Blueprint,render_template,redirect,url_for,flash,current_app

from werkzeug.utils import secure_filename

from flask_login import login_required, current_user

from models.product_model import Product

from forms.product_forms import ProductForm

from extensions import db
from flask import request

product = Blueprint("product", __name__)


# VIEW PRODUCTS
@product.route("/products")
@login_required
def view_products():

   products = Product.query.all()

   return render_template(
       "products.html",
       products=products
   )


# ADD PRODUCT
@product.route("/add-product", methods=["GET", "POST"])
@login_required
def add_product():

   if current_user.role != "admin":
       flash("Unauthorized Access")
       return redirect(url_for("auth.dashboard"))

   form = ProductForm()

   if form.validate_on_submit():

       image_file = None

       if form.image.data:

           filename = secure_filename(form.image.data.filename)

           image_path = os.path.join(
               current_app.config["UPLOAD_FOLDER"],
               filename
           )

           form.image.data.save(image_path)

           image_file = filename

       product_data = Product(

           title=form.title.data,

           description=form.description.data,

           quantity=form.quantity.data,

           image=image_file
       )

       db.session.add(product_data)

       db.session.commit()

       flash("Product Added Successfully")

       return redirect(url_for("product.view_products"))

   return render_template(
       "add_product.html",
       form=form
   )


# EDIT PRODUCT
@product.route(
    "/edit-product/<int:product_id>",
    methods=["GET", "POST"]
)
@login_required
def edit_product(product_id):

    # Allow only admins
    if current_user.role != "admin":

        flash("Unauthorized Access", "danger")

        return redirect(
            url_for("auth.dashboard")
        )

    # Get product or return 404
    product_data = Product.query.get_or_404(product_id)

    # Create empty form
    form = ProductForm()

    # Populate form during GET request
    if request.method == "GET":

        form.title.data = product_data.title

        form.description.data = product_data.description

        form.quantity.data = product_data.quantity

    # Handle form submission
    if form.validate_on_submit():

        # Update text fields
        product_data.title = form.title.data

        product_data.description = form.description.data

        product_data.quantity = form.quantity.data

        # Handle new image upload
        if form.image.data:

            filename = secure_filename(
                form.image.data.filename
            )

            image_path = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                filename
            )

            # Save uploaded image
            form.image.data.save(image_path)

            # Update database image name
            product_data.image = filename

        # Save changes
        db.session.commit()

        flash(
            "Product Updated Successfully",
            "success"
        )

        return redirect(
            url_for("product.view_products")
        )

    return render_template(
        "edit_product.html",
        form=form,
        product=product_data
    )


# DELETE PRODUCT
@product.route("/delete-product/<int:product_id>")
@login_required
def delete_product(product_id):

   if current_user.role != "admin":
       flash("Unauthorized Access")
       return redirect(url_for("auth.dashboard"))

   product_data = Product.query.get_or_404(product_id)

   db.session.delete(product_data)

   db.session.commit()

   flash("Product Deleted Successfully")

   return redirect(url_for("product.view_products"))
