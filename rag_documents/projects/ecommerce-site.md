# E-Commerce Site (FantasticMusic): Toku's Flask Web App (QUT IFN557)

## What the E-Commerce Site Is

The E-Commerce Site, named FantasticMusic, is an online shop for musical instruments that Toku built in IFN557 Rapid Web Development at QUT. Customers browse categories (guitar, bass, drums, piano, accessories, effects and scores), add items to a basket, remove one or all items, see the total and check out with a validated form. There is a search by product description and custom 404 and 500 error pages.

## How the E-Commerce Site Is Built

The site uses Python, Flask with the application factory pattern and Blueprints, SQLAlchemy with SQLite, Jinja2 templates, Bootstrap 4 and WTForms (Flask-WTF, which also provides CSRF protection). It follows MVC: models, views (controllers) and templates are separate. Orders and items have a many-to-many relationship through a join table.

The basket is tied to the session: the session stores an order ID, and if that order no longer exists in the database the app creates a new one; after checkout the session is cleared. It was a learning prototype: no login, no stock management and no production deployment. Toku took IFN557 before IFN666, so he learned server-side MVC with Flask first and then moved on to a separate API and React single-page app.
