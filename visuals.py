import random
import time

from PyQt5 import QtCore, QtGui, QtWidgets
from struct import *
import math
import os
import sys
from PyQt5.QtWidgets import (QDialog, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
                             QSizePolicy, QTableWidget, QVBoxLayout, QMenuBar, QFileDialog, QLCDNumber,
                             QCheckBox, QTabWidget, QFormLayout)
from PyQt5 import QtGui
from PyQt5.QtGui import *
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QFont
from PyQt5.QtCore import *
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PyQt5.QtCore import QPoint, Qt, QTime, QTimer
from PyQt5.QtGui import QColor, QPainter, QPolygon
from PyQt5.QtWidgets import QApplication, QWidget
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
import pyqtgraph as pg
from pyqtgraph import PlotWidget
from matplotlib import pyplot as plt
from matplotlib import image as mpimg
import numpy as np

from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5 import QtCore
import requests
import glob
import serial
from random import randint
import threading

from PyQt5 import QtCore, QtWidgets, QtSerialPort
import serial, serial.tools.list_ports
from PyQt5.QtSerialPort import QSerialPort, QSerialPortInfo

import itertools

random.seed(10)


class Compass(QWidget):
    """
    To show the rotation of the satellite, heading from the sensor
    """
    needle_to_rotate = QPolygon([
        QPoint(0, 0),
        QPoint(20, 15),
        QPoint(0, -62),
        QPoint(-20, 15),
    ])
    needle_relative_to_rotate = QPolygon([
        QPoint(0, 0),
        QPoint(5, 3),
        QPoint(0, -30),
        QPoint(-5, 3),
    ])

    needle_color = QColor(255, 0, 0)
    relative_needle_color = QColor(0, 255, 0)
    hourColor = QColor(0, 0, 0)
    minuteColor = QColor(0, 0, 250)

    secondColor = QColor(255, 0, 0)

    def __init__(self, update_timer_value, parent=None):
        super(Compass, self).__init__(parent)
        self.angle_to_rotate = 0  # Initial angle
        self.object_angle = 0  # Initial object angle
        self.update_timer_value = update_timer_value
        # timer = QTimer(self)
        # timer.timeout.connect(lambda: self.update_needles(self.object_angle, self.angle_to_rotate))
        # timer.start(self.update_timer_value)
        self.resize(600, 600)

    def update_needles(self, sat_angle, object_angle=None):

        # print('heading angles',object_angle,sat_angle)
        self.angle_to_rotate = sat_angle
        if object_angle: self.object_angle = object_angle
        self.repaint()

    def paintEvent(self, event):
        side = min(self.width(), self.height())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(self.width() / 2, self.height() / 2)
        painter.scale(side / 200, side / 200)

        painter.setPen(QColor(255, 255, 255))
        painter.drawText(-5, -65, "180")
        painter.drawText(-2, 74, "0")
        painter.drawText(55, 3, "-90")
        painter.drawText(-70, 3, "90")
        painter.drawEllipse(-77, -77, 154, 154)
        painter.drawEllipse(-87, -87, 174, 174)

        painter.setPen(Compass.secondColor)
        for i in range(12):
            painter.drawLine(78, 0, 86, 0)
            painter.rotate(45.0)

        painter.setPen(Compass.minuteColor)
        for j in range(60):
            painter.drawLine(80, 0, 80, 0)
            painter.rotate(6.0)

        painter.setPen(Compass.needle_color)
        painter.setBrush(Compass.needle_color)
        painter.save()
        painter.rotate(self.angle_to_rotate)
        painter.drawConvexPolygon(Compass.needle_to_rotate)
        painter.restore()

        # Draw the needle relative to the rotate
        painter.setPen(Compass.relative_needle_color)
        painter.setBrush(Compass.relative_needle_color)
        painter.save()
        painter.rotate(self.object_angle)
        painter.drawConvexPolygon(Compass.needle_relative_to_rotate)
        painter.restore()


class StarMap(QWidget):
    def __init__(self, update_timer_value, init_star_map):
        super().__init__()
        self.Star_map_file = '/home/floatsat/menah/Ground_Station/starmap.dart'
        self.init_star_map = init_star_map
        self.all_poss = []
        self.update_timer_value = update_timer_value
        self.resize(501, 211)
        layout = QVBoxLayout()
        layout.addWidget(self.generalTabUI())
        self.setLayout(layout)
        self.plot_star_map(init_star_map)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.MinimumExpanding,
            QtWidgets.QSizePolicy.Policy.MinimumExpanding
        )

    def read_binary(self, data):
        coords_floats = []
        for i in range(0, len(data), 8):
            coords = {'pos': (unpack('f', data[i:i + 4])[0], unpack('f', data[i + 4:i + 8])[0])}
            coords_floats.append(coords)
        return coords_floats

    def read_star_map(self, star_map_file=None, return_type='b'):
        with open(star_map_file, mode="rb") as f:
            data = f.read()
            coords_floats = self.read_binary(data)
        return coords_floats

    def generalTabUI(self):
        generalTab = QWidget()
        self.starmap_plt = pg.PlotWidget()
        self.starmap_plt.showGrid(x=True, y=True)
        self.starmap_plt.setTitle('Star Map', color='blue', size='6pt')
        layout = QVBoxLayout()
        layout.addWidget(self.starmap_plt)
        generalTab.setLayout(layout)
        generalTab.resize(501, 211)
        return generalTab

    def plot_star_map(self, Starmap_catalog):
        self.scatter = pg.ScatterPlotItem(pen=pg.mkPen(width=4, color='b'), symbol='o', size=1)
        self.starmap_plt.addItem(self.scatter)
        coords_floats = [{'pos': (Starmap_catalog[i], Starmap_catalog[i + 1])} for i in
                         range(0, len(Starmap_catalog), 2)]
        self.scatter.addPoints(coords_floats)

    def update_values(self, Starmap_catalog):
        coords_floats = [{'pos': (Starmap_catalog[i], Starmap_catalog[i + 1])} for i in
                         range(0, (len(Starmap_catalog) // 2) * 2, 2)]
        self.all_poss.extend(coords_floats)
        # self.scatter.clear()
        self.scatter.addPoints(self.all_poss)



class Graphwindow(QWidget):

    def __init__(self, update_timer_value):
        super().__init__()
        self.plot_current = None
        self.resize(321, 260)
        # Create a top-level layout
        layout = QVBoxLayout()
        self.setLayout(layout)
        # Create the tab widget with two tabs
        tabs = QTabWidget()
        tabs.addTab(self.currentUI(), "Current Plot ")
        tabs.addTab(self.voltageUI(), "Voltage Plot ")
        layout.addWidget(tabs)
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.MinimumExpanding,
            QtWidgets.QSizePolicy.Policy.MinimumExpanding
        )
        # self.timer = pg.QtCore.QTimer(self)
        # self.timer.timeout.connect(self.update_plots)
        # self.timer.start(self.update_timer_value)

    def currentUI(self):
        """Create the General page UI."""

        generalTab = QWidget()
        limits = {'xMin': -1E307, 'xMax': +1E307, 'yMin': -1E307, 'yMax': +1E307}
        styles = {'color': 'blue', 'font-size': '7pt'}

        self.plot_current = pg.PlotWidget()
        self.plot_current.getViewBox().setLimits(**limits)
        self.plot_current.showGrid(x=True, y=True)  # show the grids of x and y-axis
        self.plot_current.setTitle('Current', color='blue', size='7pt')  # set the title
        self.plot_current.setLabel('left', 'Currrent amp [°]', **styles)
        self.plot_current.setLabel('bottom', 'Second since Start', **styles)
        self.plot_current.addLegend()

        layout = QVBoxLayout()

        layout.addWidget(self.plot_current)

        generalTab.setLayout(layout)

        return generalTab

    def voltageUI(self):
        limits = {'xMin': -1E307, 'xMax': +1E307, 'yMin': -1E307, 'yMax': +1E307}
        styles = {'color': 'blue', 'font-size': '7pt'}

        tab_voltage = QWidget()
        self.plot_voltage = pg.PlotWidget()
        self.plot_voltage.getViewBox().setLimits(**limits)
        self.plot_voltage.showGrid(x=True, y=True)  # show the grids of x and y-axis
        self.plot_voltage.setTitle('Battery Voltage', color='blue', size='7pt')  # set the title
        self.plot_voltage.setLabel('left', 'Voltage [v]', **styles)
        self.plot_voltage.setLabel('bottom', 'Second since Start', **styles)
        layout = QVBoxLayout()

        layout.addWidget(self.plot_voltage)

        tab_voltage.setLayout(layout)

        return tab_voltage

    def update_plots(self, new_x_voltage_data, new_y_voltage_data, new_x_current_data=None, new_y_current_data=None):
        # Update voltage plot
        self.plot_voltage.clear()
        self.plot_voltage.plot(new_x_voltage_data, new_y_voltage_data, pen='b', name='Voltage')

        # Update current plot if data received
        if new_x_current_data and new_y_current_data:
            self.plot_current.clear()
            self.plot_current.plot(new_x_current_data, new_y_current_data, pen='b', name='Current')
