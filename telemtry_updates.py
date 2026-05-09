from collections import defaultdict

import random

import itertools
import re
import sys
from pathlib import Path

from PyQt5.QtCore import QRunnable, Qt, QObject, QThreadPool, pyqtSignal as Signal, pyqtSlot as Slot, pyqtSignal, \
    QThread
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QWidget, QGridLayout, QProgressBar, QTableWidget, \
    QTableWidgetItem
from PyQt5.QtGui import QIcon
import serial

import time

usleep = lambda x: time.sleep(x / 1000000.0)


class SerialReader(QThread):
    progress = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, port, baudrate=9600):
        super().__init__()
        self.port = port
        self.baudrate = baudrate
        self.serial = None
        self.open_serial_port()
        self.start_exp = b'$TM1.000,'
        self.stop_exp = b'$TM0.000#\n'

    def open_serial_port(self):
        try:
            self.serial = serial.Serial(self.port, self.baudrate)
            self.serial.timeout = 0.5
        except serial.SerialException as e:
            print(f"Failed to open serial port {self.port}: {e}")
            self.serial = None

    def close_serial_port(self):
        if self.serial and self.serial.is_open:
            self.serial.close()

    def old_run(self):
        if self.serial and self.serial.is_open:
            while self.serial.is_open:
                if self.serial.in_waiting > 0:
                    data = str(self.serial.readline().decode().strip())  # Read and decode data

                    self.progress.emit(data)
                    # usleep(1000)

        self.finished.emit()

    def run(self):
        while True:
            try:
                if self.serial.is_open:
                    # reading line by line for now
                    data: bytes = self.serial.read_until()
                    print(f"Data received: {data}")
                    # checking for start_exp in received line
                    # TODO strip data_frame length from entry bounds message
                    if data[:len(self.start_exp)] == self.start_exp:
                        # read data_frame
                        # TODO read data_frame length bytes and check if endswith(stop_exp) for additional integrity
                        # TODO remove stripping len(self.stop_exp)
                        # TODO evaluate timeout
                        data_frame: bytes = self.serial.read_until(self.stop_exp)[
                                            :-len(self.stop_exp)]
                        if data_frame:
                            print(f"Received {len(data_frame)} bytes between frame bounds.")
                            self.progress.emit(data_frame.decode().strip())
                        usleep(20000)
                else:
                    print("Port not open! Waiting...")
                    time.sleep(1)
            except serial.SerialException as e:
                print("Serial Exception:", e)


class TelemetryUpdater:

    def __init__(self):
        #################### init telemtry dict

        # big_telemtry_dict = self.init_telem_dict()

        # self.big_telemtry_dict = big_telemtry_dict

        self.telemetry_mapping = {
            'H': {
                'M': 'Satellite_mode',
                'S': 'Starcamera',
                'P': 'PI_on_off',
                'B': 'Battery_warning',
                'C': 'Calibration',
            },
            'S': {
                'G': 'IMU_Gyro',
                'A': 'IMU_Accel',
                'M': 'IMU_Magn',
                'T': 'IMU_Temp',
                'W': 'Battery_Power',
                'D': 'Motor_speed_voltage',
                'H': 'Heading',
                'Z': 'Velocity',
            },
            'P': {
                'E': 'Pose_Euler_Angles',
            },
            'C': {
                'O': 'control_output',
                'M': 'control_mode',
            },
            'M': {
                'X': 'Starmap_catalog',
                'N': 'Starnumber',
                'R': 'Reliability',
                'P': 'Object_Position_angle',
                'E': 'Error_report_starmapping',
                'T': 'AI_Training_progress',
            },
            'W': {
                'W': 'Starmap_Transmission_start_end',
            },

        }

    def init_telem_data(self, keys=None):

        telemetry_names = ['IMU_Gyro', 'IMU_Accel', 'IMU_Magn', 'IMU_Temp', 'Pose_Euler_Angles',
                           'Pose_Quaternion', 'Motor_speed, voltage',
                           'Heading', 'control_output', 'control_mode', 'Starmap_catalog',
                           'Starnumber', 'Reliability', 'Error_report', 'starmapping']
        special_tel = {'IMU_Gyro': 3, 'IMU_Accel': 3, 'IMU_Magn': 3, 'Pose_Euler_Angles': 3,
                       'Pose_Quaternion': 4, 'Starmap_catalog': 'long', 'Motor_speed_voltage': 2, 'Starcamera': 'bool',
                       'PI on/off': 'bool', 'Battery warning': 'bool', 'Battery_Power': 2, 'Object_Position_angle': 3}

        telemetry_data = defaultdict(list)
        if keys:
            telemetry_names = keys

        for element in telemetry_names:
            if special_tel.get(element):
                size = special_tel.get(element)

                if size == 'long':
                    telemetry_data[element] = [random.uniform(1.5, 1.9) for i in range(20)]

                elif size == 'bool':
                    telemetry_data[element] = [random.randint(0, 1)]
                else:
                    telemetry_data[element] = [random.randint(1, 2) for _ in range(size)]
            else:

                telemetry_data[element] = [random.randint(1, 2) for _ in
                                           range(1)]  ####################### size not in the special dict

        return telemetry_data

    def init_telem_dict(self):

        names = list(
            itertools.chain(*[list(self.telemetry_mapping[key].values()) for key in self.telemetry_mapping.keys()]))

        big_telemtry_dict = self.init_telem_data(names)

        return big_telemtry_dict

    def decode_telemtry(self, telemtry_dicts):
        ### data {'data': [0.0023, 0.045, 0.123]
        big_telemetry_dict = {}
        for tel_dict in telemtry_dicts:
            try:
                value_to_update = self.telemetry_mapping[tel_dict['module']][tel_dict['id']]
                new_value = tel_dict['data']
                # print(value_to_update,new_value)
                big_telemetry_dict[value_to_update] = new_value
            except:
                pass
                #print(tel_dict, '....................................')
        
        starmap_bool = None
        if 'Starmap_Transmission_start_end' in big_telemetry_dict:
            if big_telemetry_dict['Starmap_Transmission_start_end'] == 1:
                starmap_bool = True
            elif big_telemetry_dict['Starmap_Transmission_start_end'] == 0:
                starmap_bool = False


        return big_telemetry_dict, starmap_bool

    def parse_telemetry(self, telemetry_chunck):

        res = []
        for line in telemetry_chunck:
            line = str(line).strip()

            if line.startswith("$") and line.endswith("#"):
                telemetry_list = line.split("$")

                telemetry_list = [i.strip('#').strip('$') for i in telemetry_list if len(i)]
                patterns = [re.findall('[A-Z]-?\w', i) for i in telemetry_list]

                for data, pattern in zip(telemetry_list, patterns):
                    if (len(pattern)):
                        # print(pattern,data.strip(pattern[0]).split(','))

                        telem = list(map(float, data.strip(pattern[0]).split(',')))
                        ids = pattern[0][1]
                        modules = pattern[0][0]
                        res.append({'data': telem, 'id': ids, 'module': modules})
            else:

                print('wrong input ', line)
        return res
