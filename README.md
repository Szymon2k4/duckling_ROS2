# 🦆 Duckling Project - Platooning Robotów w ROS 2

[![ROS2](https://img.shields.io/badge/ROS2-Jazzy-34A853?logo=ros)](https://docs.ros.org/en/jazzy/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)](https://www.python.org/)

Projekt zrealizowany w ramach przedmiotu **Robotyka Mobilna** na kierunku Automatyka i Robotyka (AGH). Repozytorium zawiera kompletne środowisko symulacyjne oraz oprogramowanie sterujące  dla roju robotów mobilnych podążających za liderem.

Algorytm śledzenia oparty jest na wizji komputerowej (OpenCV), regulatorach proporcjonalnych (P) oraz detekcji znaczników przestrzennych. Projekt w pełni wykorzystuje architekturę rozproszoną **ROS 2**.

---

## 📸 Prezentacja Interfejsu i Działania

| Symulacja w Gazebo | Obraz z kamery (Detekcja ArUco) |
| :---: | :---: |
| <img src="docs/sym_030_025_aruco.png" width="400"> | <img src="docs/sym_030_025_cam2aruco.png" width="400"> |
| *Rój w środowisku wirtualnym* | *Interfejs wizyjny rqt_image_view* |


---

## 🛠 Technologie i Architektura

* **Środowisko:** Docker (konteneryzacja eliminuje problemy z zależnościami na różnych systemach)
* **Framework:** ROS 2 Jazzy 
* **Symulator:** Gazebo (z plikami `.sdf`)
* **Wizja:** OpenCV (detekcja znaczników ArUco)
* **Komunikacja:** DDS 

### Architektura Węzłów (Node Interface)
Paczka `follower_brainArUco.py` dynamicznie mapuje tematy w zależności od nazwy robota, nasłuchując obrazu z kamery i publikując komendy prędkości:

* **Subskrybuje:** `/world/duckling_world/model/{robot_name}/link/camera/sensor/rgb_camera/image`
* **Publikuje:** `/model/{robot_name}/cmd_vel`
* **Publikuje (Debug):** `/model/{robot_name}/debug_image`

W przypadku testów na rzeczywistym sprzęcie, należy dostosować nazwy tematów do rzeczywistych źródeł danych.

---


## 🚀 Szybki Start (Instalacja i Uruchomienie)

Dzięki pełnej konteneryzacji, uruchomienie projektu nie wymaga instalacji ROS 2 na systemie hosta. Wymagany jest jedynie zainstalowany **Docker** (oraz WSL2 w przypadku Windowsa). Poniżej instrukcje krok po kroku dla uruchomienia symualcji:

### 1. Budowa i uruchomienie środowiska
W głównym katalogu projektu uruchom kontener w tle:
```bash
docker compose up -d --build
```

### 2. Wejście do kontenera
Aby wejść do środowiska ROS 2, użyj:
```bash
docker compose exec -it duckling_si bash
```

### 3. Uruchomienie symulacji
W terminalu kontenera, uruchom symulację Gazebo:
```bash
gz sim duckling_world.sdf
```

### 4. Uruchomienie węzłów ROS 2
W nowym terminalu kontenera, uruchom węzły ROS 2:
```bash
docker exec -it duckling_sim bash
ros2 launch duckling.launch.py
```

### 5. Sterowanie liderem
W nowym terminalu kontenera, uruchom teleop do sterowania liderem:
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args-r cmd_vel:=/model/leader/cmd_vel
```

### 6. Monitorowanie i Debugowanie
W nowym terminalu kontenera, uruchom narzędzie do monitorowania obrazów:
```bash
ros2 run rqt_image_view rqt_image_view
```

### 7. Zatrzymanie środowiska
Po zakończeniu pracy, zatrzymaj kontenery:
```bash
docker compose down
```

---

Więcej informacji o strukturze projektu, implementacji algorytmu oraz szczegółach technicznych znajduje się w prezentacji wewnątrz repozytorium. 

---
W repozytorium można znaleźć również plik follower_brain.py, który jest alternatywną implementacją algorytmu bez użycia detekcji ArUco, opartą na prostych regulatorach P i detekcji krawędzi kolorowych prostokątów. Jest to wersja testowa, która może być używana do porównania z wersją ArUco.