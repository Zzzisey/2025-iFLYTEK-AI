import os
import requests
import alibabacloud_oss_v2 as oss
import hashlib

def get_file_hash(file_path):
    with open(file_path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def main():
    local_file_path = 'E:/project/must-find-job/requirements.txt'
    file_hash = get_file_hash(local_file_path)
    region = "cn-beijing"
    bucket = "find-job"
    endpoint = "oss-cn-beijing.aliyuncs.com"
    key = f"{file_hash}_{os.path.basename(local_file_path)}"
    
    credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()

    cfg = oss.config.load_default()
    cfg.credentials_provider = credentials_provider
    cfg.region = region
    if endpoint:
        cfg.endpoint = endpoint

    client = oss.Client(cfg)

    
    with open(local_file_path, 'rb') as file:
        data = file.read()

    result = client.put_object(oss.PutObjectRequest(
        bucket=bucket,
        key=key,
        body=data,
    ))

    print(f'status code: {result.status_code},'
          f' request id: {result.request_id},'
          f' content md5: {result.content_md5},'
          f' etag: {result.etag},'
          f' hash crc64: {result.hash_crc64},'
          f' version id: {result.version_id},'
    )

if __name__ == "__main__":
    main()