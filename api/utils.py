import os
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions
from supabase import create_client, Client

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_ANON_KEY")

supabase: Client = create_client(url, key)

def verify_supabase_token(jwt_token: str):
    try:
        user = supabase.auth.get_user(jwt_token)
        return user
    except Exception as e:
        print(f"Token verification failed: {e}")
        return None