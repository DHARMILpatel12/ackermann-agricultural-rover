import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'ackerman_pkg'

# Helper function to grab all files in a directory recursively
def package_files(directory):
    paths = []
    for (path, directories, filenames) in os.walk(directory):
        for filename in filenames:
            paths.append((os.path.join('share', package_name, path), [os.path.join(path, filename)]))
    return paths

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # 1. Launch Files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        
        # 2. URDF Files
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf') + glob('urdf/*.xacro')),
        
        # 3. Config Files
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        #maps 
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
        
        # 4. Meshes
        (os.path.join('share', package_name, 'meshes/new/visual'), glob('meshes/new/visual/*.STL') + glob('meshes/new/visual/*.stl')),
        (os.path.join('share', package_name, 'meshes/old/visual'), glob('meshes/old/visual/*.STL') + glob('meshes/old/visual/*.stl')),
        
        # 5. World Files (Fixed folder name to 'worlds')
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
        
        # 6. Include everything inside the models folder (mud_box, big_plant, etc.)
        *package_files('models'),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yash',
    maintainer_email='todo@todo.com',
    description='Ackermann robot simulation for ROS 2',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={'console_scripts': ['waypoint_controller = ackerman_pkg.waypoint_controller:main']},
)