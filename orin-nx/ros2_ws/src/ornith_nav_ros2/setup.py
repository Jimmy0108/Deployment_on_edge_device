from setuptools import setup

package_name = "ornith_nav_ros2"

setup(
    name=package_name,
    version="0.1.0",
    packages=[package_name],
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/ornith_nav.launch.py"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="jetson",
    maintainer_email="jetson@example.com",
    description="Ornith-1.5-9B v6 nav place extraction over ROS 2 topics",
    license="MIT",
    entry_points={
        "console_scripts": [
            "nav_node = ornith_nav_ros2.nav_node:main",
            "nav_client = ornith_nav_ros2.nav_client:main",
            "nav_bridge = ornith_nav_ros2.nav_bridge:main",
            "nav_gui = ornith_nav_ros2.gui_server:main",
        ],
    },
)
