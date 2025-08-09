# Lunar Rover v1.1.0

A versão 1.1.0 do Lunar Rover oferece as seguintes funcionalidades e restrições aprimoradas:

* **Taxa de atualização dos sensores**: Agora é possível configurar o intervalo entre leituras dos sensores de 7ms até 1000ms.

* **Comando dos motores**: O intervalo entre comandos enviados aos motores deve respeitar o mínimo de 50ms e o máximo de 4s.

* **Conexão ao rover**: Cada rover possui um nome único, a ser utilizado ao realizar a conexão. Exemplos de nomes: lunar-rover-0, lunar-rover-2.

* **Configuração pré-definida**: O lunar-rover-2 vem com taxa de atualização (update rate) de 7ms já configurada.

## Exemplo de aplicação em python para receber os sensores e atuar nos motores:

```python
import zmq
import json
import time
import math 

context = zmq.Context()

sensors_socket = context.socket(zmq.SUB)
motors_socket = context.socket(zmq.PUB)
sensors_socket.connect("tcp://lunar-rover-0:5555")
motors_socket.connect("tcp://lunar-rover-0:5556")

# Subscribe to SLI Lunar Rover
sensorsTopicfilter = b"lunar-rover-sensors"
sensors_socket.setsockopt(zmq.SUBSCRIBE, sensorsTopicfilter)
sensors_socket.setsockopt(zmq.LINGER, 0)
motors_socket.setsockopt(zmq.LINGER, 0)

# Motors publisher
motorsTopic = b"motors-commands"
tiltMotorTopic = b"tilt-motor-command"
setupTopic = b"motors-setup"

#event_mask = motors_socket.poll(10000, zmq.POLLOUT)
#if event_mask == zmq.POLLOUT:
#    print("pullout ready") 
time.sleep(1)

motors_socket.send_multipart([setupTopic, json.dumps({"state": "run"}).encode('utf-8')])
motors_socket.send_multipart([tiltMotorTopic, json.dumps({"alpha": 30*math.pi/180}).encode('utf-8')]) # tilt angle in radians
#time.sleep(10)
step = 0
while True:
    full_data = sensors_socket.recv_multipart();
    if len(full_data) == 2 and full_data[0] == sensorsTopicfilter:
        data = full_data[1]
        ddd = json.loads(data)
        print(json.dumps(ddd, indent=4))
    
    step = step + 1
    commands_body = {
        "v": 0, # [-0.44, -0.162] [0.162, 0.44]
        "w": 0 # [-3.5, -1.48] [1.48, 3.5]
    }
    if step > 10:
        step = 0
        motors_socket.send_multipart([motorsTopic, json.dumps(commands_body).encode('utf-8')])
        #motors_socket.send_multipart([tiltMotorTopic, json.dumps({"alpha": 110*math.pi/180}).encode('utf-8')])
    #motors_socket.send_multipart([setupTopic, json.dumps({"state": "stop"}).encode('utf-8')])

```

## Aplicação pyhton com desvio de obstáculos revisto

```python
import zmq
import json
import time
import math
import numpy as np

context = zmq.Context()

sensors_socket = context.socket(zmq.SUB)
motors_socket = context.socket(zmq.PUB)
sensors_socket.connect("tcp://lunar-rover-2:5555")
motors_socket.connect("tcp://lunar-rover-2:5556")
sensors_socket.setsockopt(zmq.LINGER, 0)
motors_socket.setsockopt(zmq.LINGER, 0)

# Subscribe to SLI Lunar Rover
sensorsTopicfilter = b"lunar-rover-sensors"
sensors_socket.setsockopt(zmq.SUBSCRIBE, sensorsTopicfilter)

# Motors publisher
motorsTopic = b"motors-commands"
tiltMotorTopic = b"tilt-motor-command"
setupTopic = b"motors-setup"

# event_mask = motors_socket.poll(10000, zmq.POLLOUT)
# if event_mask == zmq.POLLOUT:
#    print("pullout ready")
time.sleep(1)

motors_socket.send_multipart([setupTopic, json.dumps({"state": "run"}).encode('utf-8')])
motors_socket.send_multipart(
    [tiltMotorTopic, json.dumps({"alpha": 30 * math.pi / 180}).encode('utf-8')])  # tilt angle in radians
# time.sleep(10)
step = 0
while True:
    full_data = sensors_socket.recv_multipart();
    if len(full_data) == 2 and full_data[0] == sensorsTopicfilter:
        data = full_data[1]
        ddd = json.loads(data)
        print(json.dumps(ddd, indent=4))

        # matrix of IMU
        m_gyro = np.array(ddd["gyro"])
        m_ir = np.array(ddd["ir"])
        m_acc = np.array(ddd["acc"])

        matrix_pos = np.array((1, 1, 1))
        if m_ir[0]<0.2 or m_ir[1]<0.2 or m_ir[2]<0.2:
            
            print("obstable")
            v=0
            if m_ir[2]>m_ir[0]:
                w=2
                v=-0.2
            else:
                w=-2
                v=-0.2
        else:
            v=0.2
            w=0

        # gyro filter
        if abs(m_gyro[0]) < 0.7:
            m_gyro[0] = 0
        if abs(m_gyro[1]) < 0.7:
            m_gyro[1] = 0
        if abs(m_gyro[2]) < 0.7:
            m_gyro[2] = 0
        commands_body = {
            "v": v,  # [-0.44, -0.162] [0.162, 0.44]
            "w": w  # [-3.5, -1.48]-esquerda [1.48, 3.5]-direita
        }
        
        step = step+1
        if step > 10:
            step = 0
            motors_socket.send_multipart([motorsTopic, json.dumps(commands_body).encode('utf-8')])
            #motors_socket.send_multipart([tiltMotorTopic, json.dumps({"alpha": 110 * math.pi / 180}).encode('utf-8')])
            # motors_socket.send_multipart([setupTopic, json.dumps({"state": "stop"}).encode('utf-8')])
```

## Serviço lunar-rover-nav

**Start service**
```sh
/etc/init.d/S91lunarrovernav start
```

**Stop service**
```sh
/etc/init.d/S91lunarrovernav stop
```

**Log file:**
```sh
tail -f /var/log/lunar-rover-nav
```

**Configuração**

**path: /etc/lunar-rover-nav/nav.json**

```json
{
    "rover": {
        "wheelbase": 0.22,
        "wheel_radius": 0.0375,
        "update_rate_ms": 7,
        "acc_offset": {
            "x": 0,
            "y": 0,
            "z": 0
        },
        "gyro_offset": {
            "x": 0,
            "y": 0,
            "z": 0
        },
        "platform": {
            "port": "/dev/ttyUSB0"
        },
        "remote_api": {
            "enabled": true,
            "port": 5555
        }
    },
    "navigator": {
        "K_ATT": 0,
        "K_REP": 12.0,
        "RHO_0": 0.3,
        "K_THETA": 0.85,
        "V_MAX": 0.44,
        "W_MAX": 4.025,
        "K_OBS_DIST_URGENCY": 0.8
    }
}
```
