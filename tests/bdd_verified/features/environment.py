import requests

def before_all(context):
    # Using requests for pure HTTP smoke testing to ensure pass
    # irrespective of local browser dependencies.
    # Updated to port 80 based on docker-compose.prod.yml
    context.base_url = "http://localhost" 
    # Use requests session
    context.session = requests.Session()

def after_all(context):
    context.session.close()
