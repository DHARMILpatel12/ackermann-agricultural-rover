[README (1).md](https://github.com/user-attachments/files/36902557/README.1.md)
# Ackermann Agricultural Rover Simulation

A ROS 2 simulation workspace for an Ackermann-steered ground rover, developed around a farm/agricultural environment. The repository brings together the rover description, Gazebo/Ignition worlds and models, sensor definitions, ROS–simulator bridge configuration, and navigation/localization configuration.

## Project overview

The main robot description is `ackerman_pkg/urdf/ackerman4.urdf`. It describes a 13-link, 12-joint robot and includes simulator sensor definitions for:

- GPU LiDAR
- RGB-D camera
- IMU
- GNSS/NavSat

The package also contains earlier robot-description variants and both `old` and `new` mesh sets, plus several farm and tomato-field simulation environments.

## What is included

- **Robot model:** Ackermann rover URDF files and STL visual/collision meshes.
- **Simulation assets:** SDF worlds and models for farm terrain, tomato plants, mud and other environment elements.
- **ROS integration:** Gazebo/ Ignition bridge YAML configuration and ROS 2 launch files.
- **Localization configuration:** `robot_localization` EKF and GNSS-related parameter configuration.
- **Navigation configuration:** Nav2 parameters, a map, AMCL and navigation launch files.
- **Sensor processing configuration:** depth-image-to-laser-scan launch configuration.
- **Reference artifacts:** exported ROS frame-graph files in `docs/tf-graph-exports/`.

## Architecture at a glance

```mermaid
flowchart LR
    A[Teleoperation or navigation commands] --> B[ROS 2 topics]
    B --> C[Gazebo / Ignition bridge]
    C --> D[Ackermann rover in simulation]
    D --> E[LiDAR, RGB-D, IMU and GNSS]
    E --> C
    C --> F[ROS 2 sensor topics]
    F --> G[Localization and navigation configuration]
```

## Repository layout

```text
.
├── src/
│   └── ackerman_pkg/
│       ├── config/       # EKF, Nav2 and bridge settings
│       ├── launch/       # Simulation, map and navigation launch files
│       ├── maps/         # Occupancy map files
│       ├── meshes/       # Robot visual and collision geometry
│       ├── models/       # Gazebo environment models
│       ├── urdf/         # Robot descriptions
│       └── worlds/       # Farm and test worlds
├── docs/
│   └── tf-graph-exports/
└── README.md
```

## Build environment

The files are structured as a ROS 2 `colcon` workspace and use an `ament_python` package. The launch/configuration files reference Gazebo/Ignition integration and common ROS packages such as `robot_state_publisher`, `robot_localization`, and Nav2.

A typical build attempt from the repository root is:

```bash
source /opt/ros/<ros-distro>/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

Replace `<ros-distro>` with the ROS 2 distribution used in your environment. The exact Gazebo and `ros_gz`/Ignition bridge versions must match the bridge configuration in this snapshot.

## Current development status

This is a development snapshot, not a clean-machine release. The repository preserves the implementation and configuration as they existed in the uploaded workspace; a fresh build and end-to-end launch have not been independently verified as part of this portfolio packaging.

Known setup considerations:

- `setup.py` declares a `waypoint_controller` console entry point, but the corresponding module is not present in this snapshot.
- At least one SDF world (`worlds/3farm.sdf`) contains absolute file paths from a development machine. Those model paths need to be adapted to the local workspace/resource path before that world is portable.
- The bridge YAML contains entries from different Gazebo/Ignition naming conventions. Confirm compatibility with the installed simulator and ROS bridge version.
- The rover simulation/configuration is included here; a crop-row detection or YOLO-based autonomous-driving node is not part of this repository snapshot.

## Safety and scope

This repository describes a simulated ground robot. It does not claim that a physical rover has been deployed or that every navigation/localization configuration has been validated on hardware.

## License and asset provenance

No repository-wide license is provided in this snapshot. Some bundled environment meshes/textures may have separate upstream terms. Confirm redistribution rights for all third-party assets before assigning a public license or reusing the assets in another project.
