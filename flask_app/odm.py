import os
import docker
import shutil

def run_odm(image_dir):
    """Run OpenDroneMap in Docker to generate 3D model."""
    client = docker.from_env()
    output_dir = os.path.join('outputs', 'odm_output', os.path.basename(image_dir))
    os.makedirs(output_dir, exist_ok=True)
    
    # Run ODM container
    container = client.containers.run(
        'opendronemap/odm',
        f'--project-path /data --output {output_dir}',
        volumes={os.path.abspath(image_dir): {'bind': '/data/images', 'mode': 'rw'},
                 os.path.abspath(output_dir): {'bind': '/data/output', 'mode': 'rw'}},
        detach=True
    )
    
    # Wait for completion
    container.wait()
    
    # Check logs for errors
    logs = container.logs().decode('utf-8')
    if 'error' in logs.lower():
        raise RuntimeError(f"ODM failed: {logs}")
    
    container.remove()
    return output_dir