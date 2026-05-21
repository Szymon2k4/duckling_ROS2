# Obraz bazowy z ROS 2 Jazzy na Ubuntu
FROM osrf/ros:jazzy-desktop

# Aktualizacja systemu i instalacja paczek
RUN apt-get update && apt-get install -y \
    ros-jazzy-ros-gz \
    ros-jazzy-xacro \
    python3-colcon-common-extensions \
    nano \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Dodanie źródła środowiska ROS 2 do pliku .bashrc
RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc

# Ustawienie głównego katalogu roboczego
WORKDIR /ros2_ws
