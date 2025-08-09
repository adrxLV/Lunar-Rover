import zmq
import json
import time
import math 

context = zmq.Context()

sensors_socket = context.socket(zmq.SUB)
motors_socket = context.socket(zmq.PUB)
sensors_socket.connect("tcp://localhost:5555")
motors_socket.connect("tcp://localhost:5556")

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

motors_socket.send_multipart([setupTopic, json.dumps({"state": "calibrate"}).encode('utf-8')])
motors_socket.send_multipart([tiltMotorTopic, json.dumps({"alpha": 30*math.pi/180}).encode('utf-8')]) # tilt angle in radians
#time.sleep(10)
step = 0
gyro_x = 0
gyro_y = 0
gyro_z = 0
acc_x = 0
acc_y = 0
acc_z = 0
counter = 0
while True:
    full_data = sensors_socket.recv_multipart();
    if len(full_data) == 2 and full_data[0] == sensorsTopicfilter:
        data = full_data[1]
        ddd = json.loads(data)

        gyro_x = gyro_x + ddd["gyro"][0]
        gyro_y = gyro_y + ddd["gyro"][1]
        gyro_z = gyro_z + ddd["gyro"][2]

        acc_x = acc_x + ddd["acc"][0]
        acc_y = acc_y + ddd["acc"][1]
        acc_z = acc_z + ddd["acc"][2]
        counter = counter+1
        gyro_x_avg = gyro_x / counter
        gyro_y_avg = gyro_y / counter
        gyro_z_avg = gyro_z / counter
        acc_x_avg = acc_x / counter
        acc_y_avg = acc_y / counter
        acc_z_avg = acc_z / counter
        print(["acc:", acc_x_avg, acc_y_avg, acc_z_avg])
        print(["gyro:", gyro_x_avg, gyro_y_avg, gyro_z_avg])

