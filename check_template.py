from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('d:/tms/v2/templates'))
try:
    env.parse(env.loader.get_source(env, 'admin_dashboard.html')[0])
    print("Template is valid.")
except Exception as e:
    print(f"Template parsing failed: {e}")
