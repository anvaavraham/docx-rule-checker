% SkyWarden Surveillance Radar Station
% System Description (fictional demo document)

| Item | Value
| Document number | SW-SD-001
| Revision | C
| Prepared by | Systems Engineering
| Status | Demo data, not a real product

[[pagebreak]]

# 1. Introduction

SkyWarden is a transportable ground radar station that watches the airspace around a protected site. It finds, tracks and classifies small aircraft and drones, and passes a single air picture to the operators. This document describes the purpose of the station, its main assemblies, the way it is operated and the way it is maintained.

The document is written for operators, maintenance crews and integration engineers. It assumes a basic familiarity with radar terms but does not assume any previous experience with this station. Detailed procedures are given in separate manuals and are only summarised here.

{runs} The maximum detection range is 5|0| km| against a light aircraft in clear weather.

The station is normally deployed as one of several sensors. It can also work alone when no command network is available, in which case all tracks are stored locally and can be exported when the connection returns.

## 1.1 Intended Use

The station is intended for the protection of fixed sites such as airfields, ports and energy facilities. It is not intended for use on a moving vehicle, and it must not be used as the only source of information for air traffic control.

- Monitoring of the airspace around a fixed site
- Early warning of unidentified low-flying objects
- Recording of air activity for later investigation
- Training of new operators using recorded data

# 2. System Overview

The station consists of an antenna unit, a processing shelter, a power unit and an operator console. The antenna unit is mounted on a folding mast. The processing shelter contains the receivers, the signal processor and the network equipment. The power unit can be replaced by a mains connection when one is available on site.

{footnote} The antenna completes a full rotation at a constant rate that is selected by the operator.|In fast mode the antenna rotates at 30 revolutions per minute.

All assemblies are connected by armoured cables with keyed connectors, so that a cable cannot be inserted in the wrong socket. Each assembly reports its health to the console. A fault in one assembly is shown to the operator together with a recommended action.

## 2.1 Main Assemblies

| Assembly | Function | Location
| Antenna unit | Transmits pulses and receives echoes | Mast
| Signal processor | Extracts targets from echoes | Shelter
| Track manager | Builds and maintains tracks | Shelter
| Operator console | Displays the air picture | Shelter or remote
| Power unit | Supplies conditioned power | Trailer

{textbox} NOTE: The station can track up to 200 targets at the same time without loss of accuracy.

## 2.2 Signal Processing

Received echoes are filtered to remove reflections from the ground, buildings and rain. The remaining echoes are compared between consecutive scans. An echo that behaves like a moving object is promoted to a track, and is given a number that stays with it until the object leaves the area.

The classifier compares the behaviour of each track with a library of known patterns. It uses speed, height, manoeuvres and the shape of the echo. The result is a suggested class and a confidence level. The operator can always override the suggested class, and every override is recorded.

{hardwrap} During the acceptance trials the station detected a small quadcopter at a distance of|twelve kilometres, which exceeded the requirement set by the customer.

The library can be updated from a removable drive. An update must be signed by the manufacturer, and the station rejects any file whose signature cannot be verified. The previous library is retained, so that an update can be reversed.

# 3. Performance

This chapter summarises the behaviour of the station under typical conditions. Results depend on terrain, weather and the size of the observed object. Hills and tall buildings create blind areas, which are calculated during site planning and shown on the console as shaded zones.

| Mode | Parameter | Value
| Long range | Update interval | 6 s
| ^ | Range accuracy | 25 m
| Short range | Update interval | 2 s
| ^ | Range accuracy | 8 m

{tracked} The minimum detection height is |150 m|60 m| above the local terrain.

Heavy rain reduces the distance at which small objects can be seen. The station measures the rain level continuously and adjusts its filters. When the reduction is significant, the console displays a weather warning and the affected sector is marked in a different colour.

{break} Probability of detection:|better than 90 percent for approved target types.

Performance is verified once a year with a calibrated target. The results are stored in the station log and compared with previous years. A gradual decline usually indicates wear in the antenna drive or contamination of the antenna cover.

# 4. Operation

Two operators are needed for continuous work. One operator watches the air picture, and the other manages communication with the command centre. During quiet periods a single operator can perform both roles, provided that audible alarms are enabled.

## 4.1 Start-up

+ Check that the mast is locked and that the area around the antenna is clear.
+ Switch on the power unit and wait for the green indicator.
+ Start the processing shelter and log in at the console.
+ Run the built-in test and confirm that no faults are reported.
+ Select the operating mode and start transmission.

{runs} The station is ready for operation approx. |4.5| minutes after power is applied, i.e. once the built-in test ends.

## 4.2 Normal Operation

The console displays a map with the station in the centre. Tracks appear as symbols with a short label. Selecting a track opens a panel with its history, its suggested class and the available actions. The operator can assign a priority to a track, share it with the command centre or mark it as friendly.

Alarm zones are drawn directly on the map. When a track enters an alarm zone, the console sounds a tone and brings the track to the top of the list. The alarm remains active until an operator acknowledges it. Unacknowledged alarms are forwarded to the command centre.

{pagebreak} When two stations are connected the combined picture covers an area of more than|7,500 square kilometres and is refreshed without operator action.

## 4.3 Shutdown

Transmission must be stopped before the mast is lowered. The console guides the operator through the shutdown sequence and refuses to release the mast lock while the antenna is still moving. Recorded data should be exported before power is removed.

# 5. Maintenance

Maintenance is divided between the operators and a trained technician. Operators perform visual checks and cleaning. Technicians replace modules and perform calibration. No assembly should be opened while the station is transmitting.

| Task | Interval | Performed by
| Clean antenna cover | Weekly | Operator
| Inspect cables | Monthly | Operator
| Grease antenna drive | Every six months | Technician
| Full calibration | Yearly | Technician

{link} Spare parts are listed in the |online parts catalogue|, which also gives the lead time for each module.

{nested} Antenna drive spare kit|Motor torque|85 Nm|Bearing life|20,000 h

Every maintenance action is recorded in the station log with the name of the person who performed it. The log cannot be edited after an entry has been confirmed. A correction is made by adding a new entry that refers to the original one.

# 6. Safety

The antenna emits radio energy and must not be approached during transmission. A fence with warning signs is placed around the mast. An interlock on the gate stops transmission when the gate is opened, and transmission can only be resumed from the console.

The power unit contains high voltage. It must be disconnected and left to discharge before its cover is removed. Hearing protection is required next to the power unit when it is running. Fuel must be stored away from the shelter, and a fire extinguisher must be available at all times.

The station should not be raised in strong wind. The wind sensor on the mast warns the operator when conditions are close to the permitted limit. If the warning continues, the mast must be lowered and secured until the wind drops.

# 7. Glossary

- Track: a series of detections that belong to the same object
- Scan: one full rotation of the antenna
- Blind area: a region that is hidden from the antenna by terrain
- Interlock: a device that prevents an unsafe action
