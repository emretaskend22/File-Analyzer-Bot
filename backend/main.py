from dotenv import load_dotenv
load_dotenv()

from app.server import create_app

app = create_app()
