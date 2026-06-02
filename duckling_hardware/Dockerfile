# Obraz bazowy z ROS 2 Jazzy na Ubuntu (Ten sam, sprawdzony!)
FROM osrf/ros:jazzy-desktop

# Aktualizacja systemu i instalacja paczek dedykowanych pod sprzęt i wizję
RUN apt-get update && apt-get install -y \
    python3-colcon-common-extensions \
    ros-jazzy-cv-bridge \
    ros-jazzy-image-transport \
    ros-jazzy-rqt-image-view \
    python3-opencv \
    nano \
    wget \
    iputils-ping \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Dodanie źródła środowiska ROS 2 do pliku .bashrc
RUN echo "source /opt/ros/jazzy/setup.bash" >> /root/.bashrc

# Ustawienie głównego katalogu roboczego
WORKDIR /ros2_ws