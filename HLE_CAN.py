# -*- coding: utf-8 -*-
"""
Created on Mon Mar  3 13:47:49 2025

@author: lrittel
"""

import pandas as pd
import can
import cantools
import e2e
from typing import List
from can.notifier import MessageRecipient
import threading
import ctypes as ct
import odxtools
import json
import numpy as np
pdx_file_path_FA = r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\DiagPDX\TSG-02-TSG_FA.21.2024-10-25T16-21.pdx"
pdx_file_path_BF = r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\DiagPDX\TSG-02-TSG_BF.21.2024-10-25T16-16.pdx"
pdx_file_path_FAH = r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\DiagPDX\TSG-02-TSG_FAH.14.2024-10-25T16-22.pdx"
pdx_file_path_BFH = r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\DiagPDX\TSG-02-TSG_BFH.14.2024-10-25T16-19.pdx"
#raw_can_payload = "71 01 A1 F9 58 70 00 C3 05 2A 15 08 80 D8 FF 00 01 1F 2D 18 84 00 00 38 3B 37 C6 00 01 30 7B 58 58 00 C2 05 0E 16 08 80 D8 FF 00 01 1F A0 18 D7 00 04 38 29 37 C2 00 01 2F 13 58 3E 00 C1 05 0D 16 08 80 D8 F7 00 01 1F 87 19 1C 00 04 38 2E 37 C2 00 01 2D 9F 58 24 00 C0 01 C6 16 08 80 D8 FF 00 00 1D 20 1B 5C 00 04 38 2E 37 7E 00 01 2B EE 58 0A 00 BF 05 0C 15 08 80 D8 FF 00 01 1F 2B 18 A0 00 00 38 32 37 C6 00 01 2A 80 00 C3 3C A1 00 75 03 DC 16 08 80 D8 06 00 03 1C F2 1C 69 00 00 38 1C 37 44 00 00 BB AD 3C 87 00 74 01 9F 15 08 80 D8 0E 00 01 1C 86 1B B0 00 00 38 1C 37 56 00 00 B9 30 3C 6F 00 73 01 9E 16 08 80 D8 0E 00 01 1C 94 1C 1B 00 00 38 1C 37 4D 00 00 B7 24 3C 55 00 72 03 DA 16 08 80 D8 0C 00 03 1C A2 1C 46 00 00 38 17 37 44 00 00 B5 11 3C 3B 00 71 03 DB 16 08 80 D8 06 00 00 1C E9 1C 53 00 09 38 17 37 48 00 00 B2 F9 00 75"
#request = "72043101A1F9"
#raw_can_payload = "7101a3b20000"
#request = "72053101a3b200"
#raw_can_payload = "7101a1fd"
#request = "72053101a3b200"
pdxdb_FA = odxtools.load_pdx_file(pdx_file_path_FA)
pdxdb_BF = odxtools.load_pdx_file(pdx_file_path_BF)
pdxdb_FAH = odxtools.load_pdx_file(pdx_file_path_FAH)
pdxdb_BFH = odxtools.load_pdx_file(pdx_file_path_BFH)
"""
for service in pdxdb_FAH.diag_layer_containers:
    print(f"- {service.short_name}")
"""
TSGDB_FA = pdxdb_FA.diag_layer_containers["TSG02TSG_FA"].diag_layers[0]
TSGDB_BF = pdxdb_BF.diag_layer_containers["TSG02TSG_BF"].diag_layers[0]
# TSGDB_FAH = pdxdb_FAH.diag_layer_containers["TSG02TSG_FAH"].diag_layers[0]
# TSGDB_BFH = pdxdb_BFH.diag_layer_containers["TSG02TSG_BFH"].diag_layers[0]
def getResponse(data,request,TSGDB = TSGDB_FA):
    msg = TSGDB.decode_response(bytearray.fromhex(data),bytearray.fromhex(request[4:]))[0]
    param_dict = dict(msg.param_dict)
    req_parameters = msg.coding_object.parameters
    unit_list = []
    for i in range(len(req_parameters)):
        try:
            unit_list.append(req_parameters[i].dop.unit.long_name)
            #unit_list.append(req_parameters[i].dop.unit.short_name)
        except:
            unit_list.append("")
    value_list = []
    j = 0
    for item in param_dict.keys():
        unit = unit_list[j]
        if "HEX" not in unit:
            if type(param_dict[item]) == bytes or type(param_dict[item]) == bytearray:
                byteNr = len(param_dict[item])
                #print(param_dict[item])
                temp = param_dict[item].hex()
                temps = ""
                for k in range(byteNr):
                    
                    temps+= "0x"+temp[k*2:k*2+2] +" "
                
                #temps = "0x"+ temp[0:2] + " " + "0x" + temp[2:4]
                temps = temps.removesuffix(" ")
                value_list.append(temps)
                #value_list.append(param_dict[item].hex())
            else:
                value_list.append(param_dict[item])
        else:
            value_list.append(hex(param_dict[item]))
        
        j+=1
    series = pd.Series(value_list,index = list(param_dict.keys()))
    series2 = pd.Series(unit_list,index =list(param_dict.keys()))
    df = pd.concat([series,series2],axis = 1,keys = ["Value","Unit"])
    return  df

nvDllInt = ct.cdll.LoadLibrary (r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\ninetv.dll")
# nvDll = ct.cdll.LoadLibrary ("C:\\Program Files (x86)\\National Instruments\\Shared\\Network Variable\\ninetv.dll")
nvDllInt.CNVCreateBufferedWriter.argtypes = (ct.c_char_p, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_void_p)
nvDllInt.CNVCreateScalarDataValue.argtypes = (ct.c_void_p, ct.c_int, ct.c_int)
nvDllInt.CNVSetScalarDataValue.argtypes = (ct.c_size_t, ct.c_int,  ct.c_int)
nvDllInt.CNVPutDataInBuffer.argtypes = (ct.c_size_t, ct.c_size_t, ct.c_void_p)
nvDllInt.CNVDisposeData.argtype = (ct.c_size_t)
nvDllInt.CNVDispose.argtype = (ct.c_size_t)

nvDllDbl = ct.cdll.LoadLibrary (r"\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\ninetv.dll")
nvDllDbl.CNVCreateBufferedWriter.argtypes = (ct.c_char_p, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_int, ct.c_void_p)
nvDllDbl.CNVCreateScalarDataValue.argtypes = (ct.c_void_p, ct.c_int, ct.c_double)
nvDllDbl.CNVSetScalarDataValue.argtypes = (ct.c_size_t, ct.c_int,  ct.c_double)
nvDllDbl.CNVPutDataInBuffer.argtypes = (ct.c_size_t, ct.c_size_t, ct.c_void_p)
nvDllDbl.CNVDisposeData.argtype = (ct.c_size_t)
nvDllDbl.CNVDispose.argtype = (ct.c_size_t) 

def createSharedVariablesDouble(nameArray,localhostpath):
    writerArray = []
    dataArray = []
    statusArray = []
    retArray = []
    for name in nameArray:
        varPath = ("\\\\localhost\\" + localhostpath + "\\" + name).encode('ascii')
        CNVDouble = 11
        writer = ct.c_size_t()
        data = ct.c_size_t()
        status = ct.c_size_t()
        ret = nvDllDbl.CNVCreateBufferedWriter(varPath, 0, 0, 0, 64, 5000, 0, ct.byref(writer))
        nvDllDbl.CNVCreateScalarDataValue(ct.byref(data), CNVDouble, 0)
        writerArray.append(writer)
        dataArray.append(data)
        statusArray.append(status)
        retArray.append(ret)
    return {z[0]: list(z[1:]) for z in zip(nameArray,writerArray, dataArray, statusArray,retArray)}

def createSharedVariablesInt(nameArray,localhostpath):
    writerArray = []
    dataArray = []
    statusArray = []
    retArray = []
    for name in nameArray:
        varPath = ("\\\\localhost\\" + localhostpath + "\\" + name).encode('ascii')
        CNVInt32 = 3
        writer = ct.c_size_t()
        data = ct.c_size_t()
        status = ct.c_size_t()
        ret = nvDllInt.CNVCreateBufferedWriter(varPath, 0, 0, 0, 64, 5000, 0, ct.byref(writer))
        nvDllInt.CNVCreateScalarDataValue(ct.byref(data), CNVInt32, 0)
        writerArray.append(writer)
        dataArray.append(data)
        statusArray.append(status)
        retArray.append(ret)
    return {z[0]: list(z[1:]) for z in zip(nameArray,writerArray, dataArray, statusArray,retArray)}
def removeSharedVariables(ListDict):
    for SV in ListDict.keys():
        writer,data,status,ret = ListDict[SV]
        nvDllDbl.CNVDisposeData(data)
        nvDllDbl.CNVDispose(writer)
        nvDllInt.CNVDisposeData(data)
        nvDllInt.CNVDispose(writer)
    
nameArrayInt = ["DDSignal1","DDSignal2","DDSignal3","DRSignal1","DRSignal2","DRSignal3","PDSignal1","PDSignal2","PDSignal3","PRSignal1","PRSignal2","PRSignal3"]
nameArrayDbl = ["DDTime","DRTime","PDTime","PRTime","DDVoltage","DRVoltage","PDVoltage","PRVoltage"]
ListDict = {}
ListDict2 = {}
tasks = []
DD = []
DR = []
PD = []
PR = []
doorSwitchSecured = []
tasksDict = {}
VehicleState = 0
db = []
signals = {}
running = True
bus = 0
t1 = 0
notifier = 0
channelpcan = 1
diag_on = False
diagmsg = ""
msgClusteringOngoing = False
current_msg_cluster = ""
TSG_FA_ID = ""
TSG_BF_ID = ""
TSGResponse = ""
CNVInt32 = 3
CNVDouble = 11
LoggerListResponse = ""
loggerResponseFinished = False
DDAuto = False
DRAuto = False
PDAuto = False
PRAuto = False
import time

def getTrace(trace_path):
    TimestampDict = {}
    traceSignals = {}
    global db
    #db = cantools.database.load_file(r'\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\CAN_IPB_4.dbc')
    db = db[0]
    for msg in can.LogReader(trace_path):
        try:
            code = db.decode_message(msg.arbitration_id, msg.data)
            traceSignals.update(code)
            t = traceSignals.copy()
            TimestampDict.update({msg.timestamp:t})
        except:
            pass
    dataFinal = []
    for key in traceSignals.keys():
        data = []
        for times in TimestampDict.keys():
            try:
                data.append((times,TimestampDict[times][key]))
            except:
                pass
        dataFinal.append((key,data))
    #return (data,list(TimestampDict.keys()))
    return (dataFinal,list(traceSignals.keys()))

def getLoggerResponseList(messageList,loggername):
    global LoggerListResponse
    LoggerListResponse = ""
    loggerResponseFinished = False
    for i in range(len(messageList)):
        LoggerListResponse += "\n--------" + loggername[i] + "--------\n"
        SendTSG(messageList[i])
        start_timer = time.time()
        timer = time.time() - start_timer
        while loggerResponseFinished != True and timer < 2:
            timer = time.time() - start_timer
        LoggerListResponse += TSGResponse
    return LoggerListResponse
    
def getSignals2():
    global signals
    name = []
    value = []
    for i in signals.keys():
        if type(signals[i]) == int:
            try:
                name.append(i)
                value.append(signals[i])
            except:
                pass
    value2 = np.array(value,dtype='int64')
    return (name,value2)

def getSignals():
    global signals
    return json.dumps(signals)

def changeVehicleState(state):
    global VehicleState
    global signals
    arbit_id = 0x114
    if state == "Diag":
        PWFS = 7
    else:
        PWFS = 5
    signals.update({'ParkenWohnenFahrenState':PWFS})
    data = db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)})
    message = can.Message(arbitration_id=arbit_id, data=data, is_extended_id= False)
    VehicleState.modify_data(message)

def getTSGDFAID():
    SendTSG("7203228000")
def getTSGDBFID():
    SendTSG("7403228000")
def LVreadTSGId():
    global TSG_FA_ID,TSG_BF_ID
    return [TSG_FA_ID,TSG_BF_ID]
def getTSGResponse():
    return TSGResponse

def SendTSG(text = "74043101A1F9"):
    global bus
    global diag_on
    global diagmsg
    global current_msg_cluster,current_msg_cluster_raw,msgClusteringOngoing
    bus.send(can.Message(arbitration_id=0x6f1, data=bytearray.fromhex(text),is_extended_id=False))
    #bus.send(can.Message(arbitration_id=0x6f1, data=bytearray.fromhex("72 30 00 02"),is_extended_id=False))  
    diag_on = True
    diagmsg = text
    msgClusteringOngoing = False
    current_msg_cluster =""
    current_msg_cluster_raw =""
dftest = 0    
def writeVariable(arg) -> None:
    global signals
    global DDPosition
    global bus
    global diag_on
    global diagmsg
    global msgClusteringOngoing
    global current_msg_cluster
    global channelpcan
    global TSG_FA_ID,TSG_BF_ID
    global TSGResponse,loggerResponseFinished
    global dftest
    global DDAuto,DRAuto,PDAuto,PRAuto
    t = threading.current_thread()  
    offset = 1000
    while getattr(t, "do_run", True):
        for msg in bus:
            if msg.arbitration_id in [0x672,0x674]:
                if diag_on:
                    if msg.data.hex()[2] == "1":
                        if msg.arbitration_id == 0x672:
                                bus.send(can.Message(arbitration_id=0x6f1, data=bytearray.fromhex("72 30 00 02"),is_extended_id=False))  
                                diag_on = False
                                msgClusteringOngoing = True
                                msgnr = 0
                                msgdatalength = 0
                        if msg.arbitration_id == 0x674:
                                bus.send(can.Message(arbitration_id=0x6f1, data=bytearray.fromhex("74 30 00 02"),is_extended_id=False))  
                                diag_on = False
                                msgClusteringOngoing = True
                                msgnr = 0
                                msgdatalength = 0
                    if msg.data.hex()[2] == "0":
                        diag_on = False
                        msgClusteringOngoing = False
                        msgnr = 0
                        msgdatalength = 0
                if msgClusteringOngoing == True:
                    if msgnr == 0:
                        msgdatalength = int(msg.data.hex()[3:6],16)
                        current_msg_cluster+=msg.data.hex()[6:]
                    else:
                        current_msg_cluster+=msg.data.hex()[4:]
                    msgnr +=1
                    if len(current_msg_cluster) == 2*msgdatalength:
                        try:
                            df = getResponse(current_msg_cluster, diagmsg)
                            dftest = df
                            TSGResponse = df.to_string()
                            
                            if diagmsg in ["7203228000","7403228000"]:
                                if diagmsg == "7203228000":
                                    TSG_FA_ID = df["Value"].iloc[-1]["STAT_ECU_UID_DATA"].hex()
                                else:
                                    TSG_BF_ID = df["Value"].iloc[-1]["STAT_ECU_UID_DATA"].hex()
                        except:
                            TSGResponse = "Error"
                        loggerResponseFinished = True
                if msgClusteringOngoing == False:
                    current_msg_cluster = msg.data.hex()[4:]
                    try:
                        df = getResponse(current_msg_cluster, diagmsg)
                        dftest = df
                        TSGResponse = df.to_string()
                        if diagmsg in ["7203228000","7403228000"]:
                            if diagmsg == "7203228000":
                                TSG_FA_ID = df["Value"].iloc[-1]["STAT_ECU_UID_DATA"].hex()
                            else:
                                TSG_BF_ID = df["Value"].iloc[-1]["STAT_ECU_UID_DATA"].hex()
                    except:
                        TSGResponse = "Error"    
            else:
                if msg.arbitration_id in [0x11a,0x11c,0x11e,0x120,0x129,0x12a,0x12b,0x12c]:
                    if offset == 1000:
                        offset = msg.timestamp
                    code = db[0].decode_message(msg.arbitration_id, msg.data)
                    signals.update(code)
                    if msg.arbitration_id == 0x11a:
                        try:
                            value = ct.c_int(signals["StatusPositionWindowLifterDriverDoor"])
                        except:
                            value = ct.c_int(0)
                        try:
                            sig_list = ['StatusRunStopWindowLifterDriverDoor',
                                        'StatusOpenClosedWindowLifterDriverDoor',
                                        'StatusAutomaticRunWindowLifterDriverDoor',
                                        'StatusAntiTrapWindowLifterDriverDoor',
                                        'StatusReverseWindowLifterDriverDoor',
                                        'StatusNormalizationWindowLifterDriverDoor',
                                        'StatusInitializationWindowLifterDriverDoor',
                                        'StatusAcknowledgeMotorWindowLifterDriverDoor']
                            FLS_value = "2"
                            for i in sig_list:
                                FLS_value += str(signals[i])
                            FLS_value = ct.c_int(int(FLS_value))
                            if DDAuto == True and signals['StatusAcknowledgeMotorWindowLifterDriverDoor'] == 1:
                                sync = signals['SynchronizationSetWindowLifterDriverDoor'] +1
                                if sync > 12:
                                    sync = 0
                                temp = {"SetModeWindowLifterDriverDoor":3,
                                        "SetRunStopWindowLifterDriverDoor":1,
                                        "SetAutomaticRunWindowLifterDriverDoor":1,
                                        'SynchronizationSetWindowLifterDriverDoor':sync
                                        }
                                signals.update(temp)
                                DDAuto = False
                        except:
                            FLS_value = ct.c_int(0)
                        try:
                            FLT_value = ct.c_double(msg.timestamp-offset)
                        except:
                            FLT_value = 0
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictInt["DDSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, value)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt["DDSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_value)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl["DDTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_value)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                        else:
                            writer,data,status,ret = ListDictInt2["DDSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, value)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt2["DDSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_value)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl2["DDTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_value)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
    
                    if msg.arbitration_id == 0x11c:
                        try:
                            DRvalue = ct.c_int(signals["StatusPositionWindowLifterDriverDoorRear"])
                        except:
                            DRvalue = ct.c_int(0)
                        try:
                            sig_list = ['StatusRunStopWindowLifterDriverDoorRear',
                                        'StatusOpenClosedWindowLifterDriverDoorRear',
                                        'StatusAutomaticRunWindowLifterDriverDoorRear',
                                        'StatusAntiTrapWindowLifterDriverDoorRear',
                                        'StatusReverseWindowLifterDriverDoorRear',
                                        'StatusNormalizationWindowLifterDriverDoorRear',
                                        'StatusInitializationWindowLifterDriverDoorRear',
                                        'StatusAcknowledgeMotorWindowLifterDriverDoorRear']
                            FLS_DRvalue = "2"
                            for i in sig_list:
                                FLS_DRvalue += str(signals[i])
                            FLS_DRvalue = ct.c_int(int(FLS_DRvalue))
                            if DRAuto == True and signals['StatusAcknowledgeMotorWindowLifterDriverDoorRear'] == 1:
                                sync = signals['SynchronizationSetWindowLifterDriverDoorRear'] +1
                                if sync > 12:
                                    sync = 0
                                temp = {"SetModeWindowLifterDriverDoorRear":3,
                                        "SetRunStopWindowLifterDriverDoorRear":1,
                                        "SetAutomaticRunWindowLifterDriverDoorRear":1,
                                        'SynchronizationSetWindowLifterDriverDoorRear':sync
                                        }
                                signals.update(temp)
                                DRAuto = False
                        except:
                            FLS_DRvalue = ct.c_int(0)
                        try:
                            FLT_DRvalue = ct.c_double(msg.timestamp-offset)
                        except:
                            FLT_DRvalue = 0
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictInt["DRSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, DRvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt["DRSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_DRvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl["DRTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_DRvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                        else:
                            writer,data,status,ret = ListDictInt2["DRSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, DRvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt2["DRSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_DRvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl2["DRTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, 11, FLT_DRvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                    if msg.arbitration_id == 0x11e:
                        try:
                            PDvalue = ct.c_int(signals["StatusPositionWindowLifterPassengerDoor"])
                        except:
                            PDvalue = ct.c_int(0)
                        try:
                            sig_list = ['StatusRunStopWindowLifterPassengerDoor',
                                        'StatusOpenClosedWindowLifterPassengerDoor',
                                        'StatusAutomaticRunWindowLifterPassengerDoor',
                                        'StatusAntiTrapWindowLifterPassengerDoor',
                                        'StatusReverseWindowLifterPassengerDoor',
                                        'StatusNormalizationWindowLifterPassengerDoor',
                                        'StatusInitializationWindowLifterPassengerDoor',
                                        'StatusAcknowledgeMotorWindowLifterPassengerDoor']
                            FLS_PDvalue = "2"
                            for i in sig_list:
                                FLS_PDvalue += str(signals[i])
                            FLS_PDvalue = ct.c_int(int(FLS_PDvalue))
                            if PDAuto == True and signals['StatusAcknowledgeMotorWindowLifterPassengerDoor'] == 1:
                                sync = signals['SynchronizationSetWindowLifterPassengerDoor'] +1
                                if sync > 12:
                                    sync = 0
                                temp = {"SetModeWindowLifterPassengerDoor":3,
                                        "SetRunStopWindowLifterPassengerDoor":1,
                                        "SetAutomaticRunWindowLifterPassengerDoor":1,
                                        'SynchronizationSetWindowLifterPassengerDoor':sync
                                        }
                                signals.update(temp)
                                PDAuto = False
                        except Exception as e:
                            FLS_PDvalue = ct.c_int(0)
                        try:
                            FLT_PDvalue = ct.c_double(msg.timestamp-offset)
                        except:
                            FLT_PDvalue = 0
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictInt["PDSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, PDvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt["PDSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_PDvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl["PDTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_PDvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                        else:
                            writer,data,status,ret = ListDictInt2["PDSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, PDvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt2["PDSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_PDvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl2["PDTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_PDvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                    if msg.arbitration_id == 0x120:
                        try:
                            PRvalue = ct.c_int(signals["StatusPositionWindowLifterPassengerDoorRear"])
                        except:
                            PRvalue = ct.c_int(1)
                        try:
                            sig_list = ['StatusRunStopWindowLifterPassengerDoorRear',
                                        'StatusOpenClosedWindowLifterPassengerDoorRear',
                                        'StatusAutomaticRunWindowLifterPassengerDoorRear',
                                        'StatusAntiTrapWindowLifterPassengerDoorRear',
                                        'StatusReverseWindowLifterPassengerDoorRear',
                                        'StatusNormalizationWindowLifterPassengerDoorRear',
                                        'StatusInitializationWindowLifterPassengerDoorRear',
                                        'StatusAcknowledgeMotorWindowLifterPassengerDoorRear']
                            FLS_PRvalue = "2"
                            for i in sig_list:
                                FLS_PRvalue += str(signals[i])
                            FLS_PRvalue = ct.c_int(int(FLS_PRvalue))
                            if PRAuto == True and signals['StatusAcknowledgeMotorWindowLifterPassengerDoorRear'] == 1:
                                sync = signals['SynchronizationSetWindowLifterPassengerDoorRear'] +1
                                if sync > 12:
                                    sync = 0
                                temp = {"SetModeWindowLifterPassengerDoorRear":3,
                                        "SetRunStopWindowLifterPassengerDoorRear":1,
                                        "SetAutomaticRunWindowLifterPassengerDoorRear":1,
                                        'SynchronizationSetWindowLifterPassengerDoorRear':sync
                                        }
                                signals.update(temp)
                                PRAuto = False
                        except:
                            FLS_PRvalue = ct.c_int(0)
                        try:
                            FLT_PRvalue = ct.c_double(msg.timestamp-offset)
                        except:
                            FLT_PRvalue = 0
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictInt["PRSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, PRvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt["PRSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_PRvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl["PRTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_PRvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000) 
                        else:
                            writer,data,status,ret = ListDictInt2["PRSignal1"]
                            nvDllInt.CNVSetScalarDataValue(data, CNVInt32, PRvalue)
                            nvDllInt.CNVPutDataInBuffer(writer, data, 5000)
                            FLS_writer,FLS_data,status,ret = ListDictInt2["PRSignal2"]
                            nvDllInt.CNVSetScalarDataValue(FLS_data, CNVInt32, FLS_PRvalue)
                            nvDllInt.CNVPutDataInBuffer(FLS_writer, FLS_data, 5000) 
                            FLT_writer,FLT_data,status,ret = ListDictDbl2["PRTime"]
                            nvDllDbl.CNVSetScalarDataValue(FLT_data, CNVDouble, FLT_PRvalue)
                            nvDllDbl.CNVPutDataInBuffer(FLT_writer, FLT_data, 5000)     
                    if msg.arbitration_id == 0x129:
                        try:
                            value = ct.c_double(signals["StatusVoltageWindowLifterDriverDoor"])
                        except:
                            value = ct.c_double(0)
    
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictDbl["DDVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000) 
                        else:
                            writer,data,status,ret = ListDictDbl2["DDVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000)  
                    if msg.arbitration_id == 0x12a:
                        try:
                            value = ct.c_double(signals["StatusVoltageWindowLifterDriverDoorRear"])
                        except:
                            value = ct.c_double(0)
    
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictDbl["DRVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000) 
                        else:
                            writer,data,status,ret = ListDictDbl2["DRVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000)                         
                    if msg.arbitration_id == 0x12b:
                        try:
                            value = ct.c_double(signals["StatusVoltageWindowLifterPassengerDoor"])
                        except:
                            value = ct.c_double(0)
    
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictDbl["PDVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000) 
                        else:
                            writer,data,status,ret = ListDictDbl2["PDVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000)  
                    if msg.arbitration_id == 0x12c:
                        try:
                            value = ct.c_double(signals["StatusVoltageWindowLifterPassengerDoor"])
                        except:
                            value = ct.c_double(0)
    
                        if channelpcan == 1:
                            writer,data,status,ret = ListDictDbl["PRVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000) 
                        else:
                            writer,data,status,ret = ListDictDbl2["PRVoltage"]
                            nvDllDbl.CNVSetScalarDataValue(data, CNVDouble, value)
                            nvDllDbl.CNVPutDataInBuffer(writer, data, 5000)  
                        
def startlogger(tracesp = r"Y:\Geteilte Ablagen\HLE Competence Center\04_Development\02_Projects\01_HLE\01_Test_Lab\03_CAN Task\logfile.asc"):
    global bus
    global notifier
    savepath = tracesp + "_logfile.asc"
    logger = can.Logger(savepath) 
    listeners: List[MessageRecipient] = [
        logger
    ]
    notifier = can.Notifier(bus, listeners)
def stoplogger():
    global notifier
    notifier.stop()
    
def build_signals(Project,Customer):
    global db
    global signals
    if Customer in ["BMW","RR","Rolls-Royce"]:
        #SP 25
        msg_dict = {"InfoVehicle":[0x3BC,bytearray.fromhex("E9 B7 00 00 00 00 00 00"),3000,0xDC,"1C"],
                             "ST_RSU_CON":[0x24D,bytearray.fromhex("48 A4 E0 FF FF FF FF FF"),1000,0x73,"1C"],
                             "StatusCabrioRoof":[0x342,bytearray.fromhex("A2 14 00 C0 FF FF FF FF"),1000,0x77,"1A"],
                             "STAT_DS_VRFD":[0x35B,bytearray.fromhex("61 F3 00 FF FF FF"),200,0xDE,"Allg. Bord"],
                             "ST_CR":[0xAB,bytearray.fromhex("08 04 00 00 00 00 00 00"),200,0x36,"Allg. Bord"],
                             "CtrlFctnLightChildlockMirror":[0x1CB,bytearray.fromhex("D4 12 C0 00 FF FF FF FF"),100,0x0,"mot known"],
                             "VehicleState":[0x114,bytearray.fromhex("C5 FC 90 5B 00 00 00 50"),20, 0x0, "counter"],
                             "SetWindowLifterDriverDoor":[0x122,bytearray.fromhex('af5503000000e0ff'),50,0x5AC,"1C"],
                             "SetWindowLifterDriverDoorRear":[0x124,bytearray.fromhex("1B 6E 03 00 00 00 80 FF"),50,0x6AB,"1C"],
                             "SetWindowLifterPassengerDoor":[0x126,bytearray.fromhex("A2 6E 03 00 00 00 E0 FF"),50,0x6AC,"1C"],
                             "SetWindowLifterPassengerDoorRear":[0x128,bytearray.fromhex("A2 7E 03 00 00 00 80 FF"),50,0x7AB,"1C"],
                             "SEVStatus":[0x9B,bytearray.fromhex("68 17 F0 FF FF FF FF FF"),20,0x0,"not known"],
                             "STAT_SV_KLAPPEN":[0x2FC,bytearray.fromhex("00 00 30 E0 FF FF FF 30"),3000,0x0,"mot known"]
                             }
        for message in msg_dict.keys():
            signals.update(db[0].decode_message(msg_dict[message][0],msg_dict[message][1]))

def start_restbus(Program = "BMW - NB5",channelpcanLV = 1,SetSignalDebug = False,fd_needed = True):
    global db
    global DDret
    global restbus
    global t1
    global bus
    global notifier
    global channelpcan
    global ListDictInt,ListDictInt2,ListDictDbl,ListDictDbl2
    temp = Program.split(" - ")
    Customer = temp[0]
    Project = temp[1] 
    ListDictInt = createSharedVariablesInt(nameArrayInt,"Shared Variables")
    ListDictInt2 = createSharedVariablesInt(nameArrayInt,"Shared Variables2")
    ListDictDbl = createSharedVariablesInt(nameArrayDbl,"Shared Variables")
    ListDictDbl2 = createSharedVariablesInt(nameArrayDbl,"Shared Variables2")
    filters = [
        {"can_id": 0x11a, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x11c, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x11e, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x120, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x672, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x674, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x129, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x12a, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x12b, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x12c, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x128, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x122, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x124, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x126, "can_mask": 0x7FF, "extended": False},
        {"can_id": 0x114, "can_mask": 0x7FF, "extended": False}
    ]
    if fd_needed:
        if channelpcanLV == 1:
            bus = can.ThreadSafeBus(
                    interface='pcan',
                    channel='PCAN_USBBUS1',
                    fd=True,
                    f_clock_mhz=80,
                    nom_brp=1,
                    nom_tseg1=138,
                    nom_tseg2=21,
                    nom_sjw=21,
                    data_brp=1,
                    data_tseg1=80,
                    data_tseg2=79,
                    data_sjw=79,
                    auto_reset = True, receive_own_messages = True,can_filters=filters)
        else:
            bus = can.ThreadSafeBus(
                    interface='pcan',
                    channel='PCAN_USBBUS2',
                    fd=True,
                    f_clock_mhz=80,
                    nom_brp=1,
                    nom_tseg1=138,
                    nom_tseg2=21,
                    nom_sjw=21,
                    data_brp=1,
                    data_tseg1=80,
                    data_tseg2=79,
                    data_sjw=79,
                    auto_reset = True, receive_own_messages = True,can_filters=filters)
    else:
        if channelpcanLV == 1:
            bus = can.ThreadSafeBus(bustype='pcan', channel='PCAN_USBBUS1', bitrate=500000, auto_reset = True, receive_own_messages = True,can_filters=filters)
        else:
            bus = can.ThreadSafeBus(bustype='pcan', channel='PCAN_USBBUS2', bitrate=500000, auto_reset = True, receive_own_messages = True,can_filters=filters)
    channelpcan = channelpcanLV
    db.append(cantools.database.load_file(r'\\HLEsrvfile01\shares$\Engineering\16_Test\99_Transfer\Leri\Allgemeines\Report_Gen_Verteiler\CAN_IPB_4.dbc'))
    build_signals(Project,Customer)
    start_default_msgs(Project,Customer)
    start_CRC_msgs(Project,Customer)
    t1 =  threading.Thread(target = writeVariable, args=("task",))  
    t1.start()
    t1.do_run = True

def WL_modify(order,posi = 100):
    global DD
    global DR
    global PD
    global PR
    global db
    global signals
    global DDManual
    global DDAuto,DRAuto,PDAuto,PRAuto
    global doorSwitchSecured
    stsRunning = 3
    stsStop = 1
    if "Short" not in order:
        signals["ST_CLSY"] = 0
        if "DD" in order:
            arbit_id = 0x122
            task,msg,frame_id = DD[0]
            if "DDAutoUp" in order:
                auto = 2
                run = 2
                pos = -32765
                mode = 0
                DDAuto = True
            if "DDAutoDown" in order:
                auto = 2
                run = 2
                pos = 32765
                mode = 0
                DDAuto = True
            if "DDAutoStop" in order:
                auto = 1
                run = 0
                pos = posi
                mode = 3
            if "DDManualDown" in order:
                auto = 1
                run = 2
                pos = 32765
                mode = 0
            if "DDManualUp" in order:
                auto = 1
                run = 2
                pos = -32765
                mode = 0
            if "DDManualStop" in order:
                auto = 1
                run = 0
                pos = 32765
                mode = 0
            if "DDInit" in order:
                auto = 1
                run = 4
                pos = 0
                mode = 0
                DDAuto = True
                signals["SetInitializationWindowLifterDriverDoor"] = 1
            if "DDPercent" in order:
                pos = posi
                auto = 2
                run = 2
                mode = 0
            if "DDDenorm" in order:
                pos = posi
                auto = 0
                run = 3
                mode = 0
            if signals["SynchronizationSetWindowLifterDriverDoor"] < 12:
                signals["SynchronizationSetWindowLifterDriverDoor"] += 1
            else:
                signals["SynchronizationSetWindowLifterDriverDoor"] = 0    
            signals['SetAutomaticRunWindowLifterDriverDoor'] = auto
            
            signals['SetRunStopWindowLifterDriverDoor'] = run
            signals['SetPositionWindowLifterDriverDoor'] = pos
            signals['SetModeWindowLifterDriverDoor'] = mode
        if "DR" in order:
            arbit_id = 0x124
            task,msg,frame_id = DR[0]
            if "DRAutoUp" in order:
                auto = 2
                run = 2
                pos = -32765
                mode = 0
                DRAuto = True
            if "DRAutoDown" in order:
                auto = 2
                run = 2
                pos = 32765
                mode = 0
                DRAuto = True
            if "DRAutoStop" in order:
                auto = 1
                run = 1
                pos = posi
                mode = 3
                DRAuto = True
            if "DRInit" in order:
                auto = 1
                run = 4
                pos = 0
                mode = 0
                DRAuto = True
                signals["SetInitializationWindowLifterDriverDoorRear"] = 1
            if "DRManualDown" in order:
                auto = 1
                run = 2
                pos = 32765
                mode = 0
            if "DRManualUp" in order:
                auto = 1
                run = 2
                pos = -32765
                mode = 0
            if "DRManualStop" in order:
                auto = 1
                run = 0
                pos = 32765
                mode = 0
            if "DRPercent" in order:
                pos = posi
                auto = 2
                run = 2
                mode = 0
            if "DRDenorm" in order:
                pos = posi
                auto = 0
                run = 3
                mode = 0
            if signals["SynchronizationSetWindowLifterDriverDoorRear"] < 12:
                signals["SynchronizationSetWindowLifterDriverDoorRear"] += 1
            else:
                signals["SynchronizationSetWindowLifterDriverDoorRear"] = 0    
            signals['SetAutomaticRunWindowLifterDriverDoorRear'] = auto
            signals['SetRunStopWindowLifterDriverDoorRear'] = run
            signals['SetPositionWindowLifterDriverDoorRear'] = pos
            signals['SetModeWindowLifterDriverDoorRear'] = mode
        if "PD" in order:
            arbit_id = 0x126
            task,msg,frame_id = PD[0]
            if "PDAutoUp" in order:
                auto = 2
                run = 2
                pos = -32765
                mode = 0
                PDAuto = True
            if "PDAutoDown" in order:
                auto = 2
                run = 2
                pos = 32765
                mode = 0
                PDAuto = True
            if "PDAutoStop" in order:
                auto = 1
                run = 1
                pos = posi
                mode = 3
            if "PDInit" in order:
                auto = 1
                run = 4
                pos = 0
                mode = 0
                PDAuto = True
                signals["SetInitializationWindowLifterPassengerDoor"] = 1
            if "PDManualDown" in order:
                auto = 1
                run = 2
                pos = 32765
                mode = 0
            if "PDManualUp" in order:
                auto = 1
                run = 2
                pos = -32765
                mode = 0
            if "PDManualStop" in order:
                auto = 1
                run = 0
                pos = 32765
                mode = 0
            if "PDPercent" in order:
                pos = posi
                auto = 2
                run = 2
                mode = 0
            if "PDDenorm" in order:
                pos = posi
                auto = 0
                run = 3
                mode = 0
            if signals["SynchronizationSetWindowLifterPassengerDoor"] < 12:
                signals["SynchronizationSetWindowLifterPassengerDoor"] += 1
            else:
                signals["SynchronizationSetWindowLifterPassengerDoor"] = 0    
            signals['SetAutomaticRunWindowLifterPassengerDoor'] = auto
            signals['SetRunStopWindowLifterPassengerDoor'] = run
            signals['SetPositionWindowLifterPassengerDoor'] = pos
            signals['SetModeWindowLifterPassengerDoor'] = mode
        if "PR" in order:
            arbit_id = 0x128
            task,msg,frame_id = PR[0]
            if "PRAutoUp" in order:
                auto = 2
                run = 2
                pos = -32765
                mode = 0
                PRAuto = True
            if "PRAutoDown" in order:
                auto = 2
                run = 2
                pos = 32765
                mode = 0   
                PRAuto = True
            if "PRAutoStop" in order:
                auto = 1
                run = 1
                pos = posi
                mode = 3
            if "PRInit" in order:
                auto = 1
                run = 4
                pos = 0
                mode = 0
                PRAuto = True
                signals["SetInitializationWindowLifterPassengerDoorRear"] = 1
            if "PRManualDown" in order:
                auto = 1
                run = 2
                pos = 32765
                mode = 0
            if "PRManualUp" in order:
                auto = 1
                run = 2
                pos = -32765
                mode = 0
            if "PRManualStop" in order:
                auto = 1
                run = 0
                pos = 32765
                mode = 0
            if "PRPercent" in order:
                pos = posi
                auto = 2
                run = 2
                mode = 0
            if "PRDenorm" in order:
                pos = posi
                auto = 0
                run = 3
                mode = 0
            if signals["SynchronizationSetWindowLifterPassengerDoorRear"] < 12:
                signals["SynchronizationSetWindowLifterPassengerDoorRear"] += 1
            else:
                signals["SynchronizationSetWindowLifterPassengerDoorRear"] = 0    
            signals['SetAutomaticRunWindowLifterPassengerDoorRear'] = auto
            signals['SetRunStopWindowLifterPassengerDoorRear'] = run
            signals['SetPositionWindowLifterPassengerDoorRear'] = pos
            signals['SetModeWindowLifterPassengerDoorRear'] = mode  
        data = db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)})
        message = can.Message(arbitration_id=arbit_id, data=data, is_extended_id= False)
        task.modify_data(message)
    else:
        #signals["ST_CLSY"] = 1
        if "DDShortUp" in order:
            signals['ST_DSW_DRD'] = 0
            signals['ST_DSW_DRD_VRFD'] = 0
        if "DDShortDown" in order:
            signals['ST_DSW_DRD'] = 1
            signals['ST_DSW_DRD_VRFD'] = 1
        if "DRShortUp" in order:
            signals['ST_DSW_DRDR'] = 0
            signals['ST_DSW_DRDR_VRFD'] = 0
        if "DRShortDown" in order:
            signals['ST_DSW_DRDR'] = 1
            signals['ST_DSW_DRDR_VRFD'] = 1
        if "PDShortUp" in order:
            signals['ST_DSW_PSD'] = 0
            signals['ST_DSW_PSD_VRFD'] = 0
        if "PDShortDown" in order:
            signals['ST_DSW_PSD'] = 1 
            signals['ST_DSW_PSD_VRFD'] = 1 
        if "PRShortUp" in order:
            signals['ST_DSW_PSDR'] = 0
            signals['ST_DSW_PSDR_VRFD'] = 0
        if "PRShortDown" in order:
            signals['ST_DSW_PSDR'] = 1
            signals['ST_DSW_PSDR_VRFD'] = 1
        for arbit_id in [0x2fc,0x35B]:
            if arbit_id == 0x2fc:
                task = tasksDict["STAT_SV_KLAPPEN"]
            if arbit_id == 0x35B:
                task,msg,frame_id = doorSwitchSecured[0]
            data = db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)})
            message = can.Message(arbitration_id=arbit_id, data=data, is_extended_id= False)
            task.modify_data(message)

def start_default_msgs(Project = "NA5", Customer = "BMW"):
    global bus
    global tasks
    global tasksDict
    if Customer in ["BMW","RR","Rolls-Royce"]:
        Canoe_NA5_sig_NOCRC_SP25 = {
                          "WakeUpClient_2":[0xb5,bytearray.fromhex("00 00 00 00 FF FF FF FF"),1000],
                          "WakeUpClient_5":[0xb8,bytearray.fromhex("00 00 00 00 FF FF FF FF"),1000],
                         "Networkmanagement3_Status":[0x510,bytearray.fromhex("40 10 10 00 FC 90 5B 00"),100],
                         "BusCounterID":[0x781,bytearray.fromhex("F0 00"),200],
                         "StatusMonitorTC":[0x789,bytearray.fromhex("00 00 00 FF FF FF FF FF"),3000],
                         "StatusMonitorZustandsmaster":[0x784,bytearray.fromhex("00 00 00 00 00 00 F0 FF"),3000],
                         "OccupantModelSeatLeftRow1":[0x245,bytearray.fromhex("F0 00 00 F0 FF FF FF FF"),3000],
                         "OccupantModelSeatRightRow1":[0x247,bytearray.fromhex("F0 00 00 F0 FF FF FF FF"),3000],
                         "SetExteriorMirror":[0x218,bytearray.fromhex("00 00 00 00 00 E0 00 F0"),3000],
                         "STAT_SV_KLAPPEN":[0x2FC,bytearray.fromhex("00 00 30 E0 FF FF FF 30"),160],
                         "StatusDoorLock":[0x1BF,bytearray.fromhex("00 00 00 00 00 FF FF FF"),3000],
                         "CTR_FH_SHD_ZENTRALE":[0x26E,bytearray.fromhex("38 3F 38 C0 FF FF FF FF"),3000],
                         "AmbientTemperature":[0x4C7,bytearray.fromhex("00 00 00 00 FF FF FF FF"),3000],
                         "StatusTargetBlower":[0x4AB,bytearray.fromhex("00 FF FF FF FF FF FF FF"),1000],
                         "CommandEFuseDriverDoor":[0x81,bytearray.fromhex("FF F0 00 00 00 00 FF FF"),1000],
                         "CommandEFuseDriverDoorRear":[0x85,bytearray.fromhex("FF F0 00 00 00 00 FF FF"),1000],
                         "CommandEFusePassengerDoor":[0x83,bytearray.fromhex("FF F0 00 00 00 00 FF FF"),1000],
                         "CommandEFusePassengerDoorRear":[0x87,bytearray.fromhex("FF F0 00 00 00 00 FF FF"),1000],
                         "BasisDatenEnergiebordnetz":[0x1EC,bytearray.fromhex("00 F0 00 00 FF FF 03 C0"),1000],
                         "StatusCaCl":[0xA0,bytearray.fromhex("00 00 00 00 00 00 00 00"),1000],
                         "CoordinationXADWarningSteeringWheel":[0x1B6,bytearray.fromhex("FF FF 00 FF FF FF FF FF"),1000],
                         "DIAG_OBD_ENG":[0x397,bytearray.fromhex("00 00 00 00 FE FF FF"),1000],
                         "ST_TUN":[0x368,bytearray.fromhex("00 00 00 00"),1000],
                         "DimmingInteriorIlluminationCalculated":[0x332,bytearray.fromhex("C0 00 00 F0 FF FF FF FF"),700],
                         "BodyAdaptedEgoMotionData3":[0x29A,bytearray.fromhex("00 00 00 00 FF FF FF FF"),100],
                         "ControlSurfaceHeatingDoorDRRow1":[0x24F,bytearray.fromhex("00 00 F8 FF FF FF FF 00"),100],
                         "ControlSurfaceHeatingDoorDRRow2":[0x251,bytearray.fromhex("00 00 F8 FF FF FF FF 00"),100],
                         "ControlSurfaceHeatingDoorPSRow1":[0x253,bytearray.fromhex("00 00 F8 FF FF FF FF 00"),100],
                         "ControlSurfaceHeatingDoorPSRow2":[0x254,bytearray.fromhex("00 00 F8 FF FF FF FF 00"),100],
                         "BasisDateFahren":[0x1A3,bytearray.fromhex("00 00 00 00 00 00 00 FF"),200],
                         "SecocCntMessage":[0xD01640,bytearray.fromhex("00 00 00 00 00 00 00 00"),200],
                         "ExteriorLightSatelliteData":[0x172,bytearray.fromhex("00 00 00 00 00 F0 FF FF"),200],
                         "ControlVisionAccessFront":[0xDC,bytearray.fromhex("00 00 00 FF 00 00 00 FF"),10],
                         "ControlVisionAccessRear":[0xDD,bytearray.fromhex("00 00 00 FF 00 00 00 FF"),10]
                     }
        if Customer in ["RR","Rolls-Royce"]:
            temp = {"WakeUpClient_2":[0xb5,bytearray.fromhex("FF FF FF FF FF FF FF FF"),1000],
                    "WakeUpClient_5":[0xb8,bytearray.fromhex("FF FF FF FF FF FF FF FF"),1000]}
            Canoe_NA5_sig_NOCRC_SP25.update(temp)
        if Project == "G50":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 34 32 38 31 34"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("12 1b cc 12"),100]}
        if Project == "NA5":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 31 32 33 34 35 36"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("27 0A 76 4D"),100]}
        if Project == "NA6":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 33 31 36 34 30"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("6e 1f 9f D8"),100]}
        if Project == "NA7":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("44 41 30 33 33 35 34"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("4d 0c 76 ad"),100]}
        if Project == "NB5":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 35 30 33 34 36"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("84 88 32 c1"),100]}
        if Project == "NA3":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 34 32 38 31 34"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("1c 6e 9d 5e"),100]}
        if Project == "RR45":
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 35 33 38 37 30"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("32 e4 06 16"),100]}
        if Project not in ["G50","NA5","NA6","NA7","NB5","RR45","NA3"]:
            VPC_VIN = {"FAHRGESTELLNUMMER":[0x380,bytearray.fromhex("48 59 35 33 38 37 30"),100],
                   "VehicleProfileCS":[0x26C,bytearray.fromhex("32 e4 06 16"),100]}
        Canoe_NA5_sig_NOCRC_SP25.update(VPC_VIN)
        bus.send(can.Message(arbitration_id=0xb5, data=bytearray.fromhex("00 FF FF FF FF 00 00 00"), is_extended_id=False))
        for item in list(Canoe_NA5_sig_NOCRC_SP25.keys()):
            frame_id = Canoe_NA5_sig_NOCRC_SP25[item][0]
            data = Canoe_NA5_sig_NOCRC_SP25[item][1]
            if frame_id > 0xFFF:
                is_e = True
            else:
                is_e = False
            msg = can.Message(arbitration_id=frame_id, data=data, is_extended_id=is_e)
            tasksDict.update({item:bus.send_periodic(msg, period =  Canoe_NA5_sig_NOCRC_SP25[item][2]/1000)})
            #tasks.append(bus.send_periodic(msg, period =  Canoe_NA5_sig_NOCRC_SP25[item][2]/1000))

def sendMessage(arbit_id,data):
    global bus
    global diag_on
    global diagmsg
    global current_msg_cluster,current_msg_cluster_raw,msgClusteringOngoing
    if len(data)>8:
        fd = True
    else:
        fd = False
    if arbit_id > 0xFFF:
        is_e = True
    else:
        is_e = False
    message = can.Message(arbitration_id=arbit_id, data=bytearray.fromhex(data), is_extended_id= is_e,is_fd = fd)
    bus.send(message)
    diag_on = True
    diagmsg = data
    msgClusteringOngoing = False
    current_msg_cluster =""
    current_msg_cluster_raw =""

def start_CRC_msgs(Project = "G50", Customer = "BMW"):
    global bus
    global tasks
    global DD
    global DR
    global PD
    global PR
    global VehicleState
    global doorSwitchSecured
    if Customer in ["BMW","RR","Rolls-Royce"]:
        #SP 25
        msg_dict = {"InfoVehicle":[0x3BC,bytearray.fromhex("E9 B7 00 00 00 00 00 00"),3000,0xDC,"1C"],
                             "ST_RSU_CON":[0x24D,bytearray.fromhex("48 A4 E0 FF FF FF FF FF"),1000,0x73,"1C"],
                             "StatusCabrioRoof":[0x342,bytearray.fromhex("A2 14 00 C0 FF FF FF FF"),1000,0x77,"1A"],
                             "STAT_DS_VRFD":[0x35B,bytearray.fromhex("61 F3 00 FF FF FF"),200,0xDE,"Allg. Bord"],
                             "ST_CR":[0xAB,bytearray.fromhex("08 04 00 00 00 00 00 00"),200,0x36,"Allg. Bord"],
                             "CtrlFctnLightChildlockMirror":[0x1CB,bytearray.fromhex("D4 12 C0 00 FF FF FF FF"),100,0x0,"mot known"],
                             "VehicleState":[0x114,bytearray.fromhex("C5 FC 90 5B 00 00 00 50"),20, 0x0, "counter"],
                             "SetWindowLifterDriverDoor":[0x122,bytearray.fromhex('af5503000000e0ff'),50,0x5AC,"1C"],
                             "SetWindowLifterDriverDoorRear":[0x124,bytearray.fromhex("1B 6E 03 00 00 00 80 FF"),50,0x6AB,"1C"],
                             "SetWindowLifterPassengerDoor":[0x126,bytearray.fromhex("A2 6E 03 00 00 00 E0 FF"),50,0x6AC,"1C"],
                             "SetWindowLifterPassengerDoorRear":[0x128,bytearray.fromhex("A2 7E 03 00 00 00 80 FF"),50,0x7AB,"1C"],
                             "SEVStatus":[0x9B,bytearray.fromhex("68 17 F0 FF FF FF FF FF"),20,0x0,"not known"]
                             }
    for item in list(msg_dict.keys()):
        frame_id = msg_dict[item][0]
        data = msg_dict[item][1]
        CRCID = msg_dict[item][3]
        msg = can.Message(arbitration_id=frame_id, data=data,is_extended_id=False)
        if frame_id == 0x114:
            #messages = build_counter_msgs(msg)
            VehicleState=bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message5)
        if frame_id in [0x122,0x124,0x126,0x128]:
            if frame_id == 0x122:
                DD.append([bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message1),msg,frame_id])
            if frame_id == 0x124:
                DR.append([bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message2),msg,frame_id])
            if frame_id == 0x126:
                PD.append([bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message3),msg,frame_id])
            if frame_id == 0x128:
                PR.append([bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message4),msg,frame_id])
        if frame_id == 0x35B:
            doorSwitchSecured.append([bus.send_periodic(msg, msg_dict[item][2]/1000, modifier_callback=update_message7),msg,frame_id])
        # #if frame_id == 0x24D:
            #tasks.append([bus.send_periodic(msg, Canoe_NA5_sig_CRC[item][2]/1000, modifier_callback=update_message6),msg,frame_id])
            
def close_bus1():
    global bus,restbus,DDPosition,DDStroke,DDTime,db,running,t1,notifier
    running = False
    #DDStroke,DDTime = strokeDD(db[0],0x11a)
    t1.do_run = False
    removeSharedVariables(ListDict)
    removeSharedVariables(ListDict2)
    notifier.stop()
    bus.shutdown()
    return (DDStroke,DDTime)

def close_bus():
    global bus
    global restbus
    global DDPosition
    global DDStroke
    global DDTime
    global db
    global running
    global t1
    running = False
    t1.do_run = False
    removeSharedVariables(ListDict)
    removeSharedVariables(ListDict2)
    bus.shutdown()
    
def search_msgs(message_configs,search_id):
    for item in list(message_configs.keys()):
        frame_id = message_configs[item]["frame_id"]
        cycle_time = message_configs[item]["Cycle_time"]
        if frame_id == search_id:
            print(item)
            print(cycle_time)

def compare_traces(message_configs,traces_id):
    restbuslist= []
    for item in list(message_configs.keys()):
        frame_id = message_configs[item]["frame_id"]
        if hex(frame_id) in traces_id.values.apply(int.from_bytes(bytes)):
            restbuslist.append(frame_id)
    return restbuslist
            
def set_bit(original_int:int, start_bit_pos:int,
            number_of_bits:int, bit_value:bool):
    mask = (1 << number_of_bits) - 1 << start_bit_pos
    if bit_value:
        return original_int | mask
    return original_int & ~mask

def update_message1(message: can.Message) -> None:
    global signals
    global db
    arbit_id = 0x122
    data = bytearray(db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)}))
    e2e.p01.e2e_p01_protect(data, len(data)-1,0xAC)
    code = db[0].decode_message(arbit_id, data)
    signals.update(code) 
    message.data = data
    
def update_message2(message: can.Message) -> None:
    global signals
    global db
    arbit_id = 0x124
    data = bytearray(db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)}))
    e2e.p01.e2e_p01_protect(data, len(data)-1,0xAB)
    code = db[0].decode_message(arbit_id, data)
    signals.update(code) 
    message.data = data

def update_message3(message: can.Message) -> None:
    global signals
    global db
    arbit_id = 0x126
    data = bytearray(db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)}))
    e2e.p01.e2e_p01_protect(data, len(data)-1,0xAC)
    code = db[0].decode_message(arbit_id, data)
    signals.update(code) 
    message.data = data
    
def update_message4(message: can.Message) -> None:
    global signals
    global db
    arbit_id = 0x128
    data = bytearray(db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)}))
    e2e.p01.e2e_p01_protect(data, len(data)-1, 0xAB)
    code = db[0].decode_message(arbit_id, data)
    signals.update(code) 
    message.data = data

def update_message6(message: can.Message) -> None:
    data = bytearray.fromhex(message.data.hex())
    e2e.p01.e2e_p01_protect(data, len(data)-1, 0x73)
    message.data = data
    
def update_message5(message: can.Message) -> None:
    global db
    code = db[0].decode_message(0x114,message.data)
    counter = code["CounterVehicleState"]
    if counter >= 12:
        code["CounterVehicleState"] = 0
    else:
        code["CounterVehicleState"] += 1
    message.data = db[0].encode_message(0x114,code)

def update_message7(message: can.Message) -> None:
    global signals
    global db
    arbit_id = 0x35B
    data = bytearray(db[0].encode_message(arbit_id, {k: signals[k] for k in (db[0].get_message_by_frame_id(arbit_id).signal_tree)}))
    e2e.p01.e2e_p01_protect(data, len(data)-1, 0xDE)
    code = db[0].decode_message(arbit_id, data)
    signals.update(code) 
    message.data = data
