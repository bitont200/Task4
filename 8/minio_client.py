from minio import Minio
from minio.error import S3Error
import random
import string
import io

client = Minio(
    "localhost:9000",  
    access_key="admin", 
    secret_key="minioadmin123", 
    secure=False  
)

BUCKET_NAME = "my-bucket"

if not client.bucket_exists(BUCKET_NAME):
    client.make_bucket(BUCKET_NAME)
    print(f"Bucket created: {BUCKET_NAME}")

def create_random_object():
    random_name = ''.join(random.choices(string.ascii_lowercase, k=8)) + ".txt"
    
    random_data = ''.join(random.choices(string.ascii_letters + string.digits, k=100))
    
    data_bytes = random_data.encode('utf-8')
    data_stream = io.BytesIO(data_bytes)
    
    client.put_object(
        BUCKET_NAME,
        random_name,
        data_stream,
        length=len(data_bytes)
    )
    
    print(f"Object {random_name} created!")
    return random_name


def list_objects():
    print("Object list:")
    objects = client.list_objects(BUCKET_NAME)
    
    object_names = []
    for obj in objects:
        print(f"  • {obj.object_name} (Size: {obj.size} bytes)")
        object_names.append(obj.object_name)
    
    return object_names


def read_object(object_name):
    try:
        response = client.get_object(BUCKET_NAME, object_name)
        data = response.read().decode('utf-8')
        response.close()
        response.release_conn()
        
        print(f"Reading object {object_name}:")
        print(f"Data: {data[:50]}...")
        return data
    except S3Error as e:
        print(f"Error while reading {e}")


def remove_object(object_name):
    try:
        client.remove_object(BUCKET_NAME, object_name)
        print(f"Object {object_name} deleted!")
    except S3Error as e:
        print(f"Error while deleting {e}")


def update_object(object_name):   
    new_data = "UPDATED: " + ''.join(random.choices(string.ascii_letters, k=50))
    data_bytes = new_data.encode('utf-8')
    data_stream = io.BytesIO(data_bytes)
    
    client.put_object(
        BUCKET_NAME,
        object_name,
        data_stream,
        length=len(data_bytes)
    )
    
    print(f"Object {object_name} updated!")
    print(f"Updated data: {new_data}")

if __name__ == "__main__":
    print("MinIO Client Demo:\n")
    
    print("Create Objects:")
    obj1 = create_random_object()
    obj2 = create_random_object()
    
    print("\nList Objects:")
    objects = list_objects()
    
    print("\nReads first Object:")
    if objects:
        read_object(objects[0])
    
    print("\nUpdate first Object:")
    if objects:
        update_object(objects[0])
        read_object(objects[0])  
    
    print("\nRemoves second Object:")
    if len(objects) > 1:
        remove_object(objects[1])

    print("\nList Objects:")
    list_objects()