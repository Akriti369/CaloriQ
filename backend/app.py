"""
Flask Application
CaloriQ AI Food Nutrition Scanner
"""

from flask import (
    Flask,
    flash,
    redirect,
    url_for,
)

from backend.config import (
    SECRET_KEY,
    UPLOAD_FOLDER,
    MAX_CONTENT_LENGTH,
)

from backend.routes import main


# ==========================================================
# APPLICATION FACTORY
# ==========================================================

def create_app():
    """
    Create and configure the Flask application.

    Returns:
        Flask: Configured Flask application instance.
    """

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )


    # ======================================================
    # APPLICATION CONFIGURATION
    # ======================================================

    app.config["SECRET_KEY"] = SECRET_KEY

    app.config["UPLOAD_FOLDER"] = str(
        UPLOAD_FOLDER
    )

    app.config["MAX_CONTENT_LENGTH"] = (
        MAX_CONTENT_LENGTH
    )


    # ======================================================
    # REGISTER ROUTES
    # ======================================================

    app.register_blueprint(
        main
    )


    # ======================================================
    # ERROR HANDLERS
    # ======================================================

    @app.errorhandler(413)
    def file_too_large(error):
        """
        Handle uploaded files larger than 10 MB.
        """

        flash(
            "Image is too large. "
            "Maximum allowed size is 10 MB.",
            "error"
        )

        return redirect(
            url_for("main.index")
        )


    @app.errorhandler(404)
    def page_not_found(error):
        """
        Handle invalid URLs.
        """

        return (
            """
            <!DOCTYPE html>
            <html>
            <head>
                <title>404 | CaloriQ</title>
            </head>

            <body>
                <h1>404 - Page Not Found</h1>

                <p>
                    The requested page does not exist.
                </p>

                <a href="/">
                    Return to CaloriQ
                </a>
            </body>
            </html>
            """,
            404
        )


    @app.errorhandler(500)
    def internal_server_error(error):
        """
        Handle unexpected server errors.
        """

        return (
            """
            <!DOCTYPE html>
            <html>
            <head>
                <title>500 | CaloriQ</title>
            </head>

            <body>
                <h1>500 - Internal Server Error</h1>

                <p>
                    Something went wrong on the server.
                    Please try again.
                </p>

                <a href="/">
                    Return to CaloriQ
                </a>
            </body>
            </html>
            """,
            500
        )


    # ======================================================
    # RETURN APPLICATION
    # ======================================================

    return app


# ==========================================================
# APPLICATION INSTANCE
# ==========================================================

app = create_app()