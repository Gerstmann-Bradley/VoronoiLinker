# !!! Disclaimer: Use the contents of this file at your own risk !!!
# 100% of the content of this file contains malicious code!!

bl_info = {'name':"Voronoi Linker", 'author':"ugorek",
           'version':(5,0,2), 'blender':(4,0,2), 'created':"2024.03.06",
           'info_supported_blvers': "b4.0.2 – b4.0.2",
           'description':"Various utilities for nodes connecting, based on distance field.", 'location':"Node Editor",
           'warning':"", 
           'category':"Node",
           'wiki_url':"https://github.com/ugorek000/VoronoiLinker/wiki", 'tracker_url':"https://github.com/ugorek000/VoronoiLinker/issues"}

from builtins import len as length
import bpy, ctypes, rna_keymap_ui, bl_keymap_utils
import blf, gpu, gpu_extras.batch

from math import pi, cos, sin
from mathutils import Vector as Vec
Vec2 = Col4 = Vec

import platform
from time import perf_counter, perf_counter_ns
import copy

dict_classes = {}
dict_vtClasses = {}

voronoiAddonName = bl_info['name'].replace(" ","")
class VoronoiAddonPrefs(bpy.types.AddonPreferences):
    bl_idname = voronoiAddonName

list_kmiDefs = []
dict_setKmiCats = {'grt':set(), 'oth':set(), 'spc':set(), 'qqm':set(), 'cus':set()}

def SmartAddToRegAndAddToKmiDefs(cls, txt, dict_props={}):
    dict_numToKey = {"1":'ONE', "2":'TWO', "3":'THREE', "4":'FOUR', "5":'FIVE', "6":'SIX', "7":'SEVEN', "8":'EIGHT', "9":'NINE', "0":'ZERO'}
    dict_classes[cls] = True
    dict_vtClasses[cls] = True
    list_kmiDefs.append( (cls.bl_idname, dict_numToKey.get(txt[4:], txt[4:]), txt[0]=="S", txt[1]=="C", txt[2]=="A", txt[3]=="+", dict_props) )

isWin = platform.system()=='Windows'

viaverIsBlender4 = bpy.app.version[0]>=4 #imp

voronoiAnchorCnName = "Voronoi_Anchor" 
voronoiAnchorDtName = "Voronoi_Anchor_Dist"
voronoiSkPreviewName = "voronoi_preview"
voronoiPreviewResultNdName = "SavePreviewResult"

def GetUserKmNe():
    return bpy.context.window_manager.keyconfigs.user.keymaps['Node Editor']

#It may be worth someday adding the tool for modification in the process of the tool itself, for example, the ALT option for ALT D for VQDT. Now even more relevant for VWT.

#Somewhere in the comments, the phrase "editor type" can be used-the same as "type of wood"; This refers to 4 classic built -in editors, and they are also types of trees.

#For some tools there are the same constants among themselves, but with their prefixes; It is spaced for convenience so as not to "rent" from other tools.

#Actual needs for VL, currently available at the moment (?) Via oops:
# 1. Is Geovewer active (by heading) and/or active-testing right now? (At a low level, not reading from Spreadsheet)
# 2. An unambiguous definition for the context of the editor, through which the NOD is higher than the level, the user entered the current group.
# 3. How to distinguish common class Enum from unique enum for this nod?
# 4. Change the type of field that he previously examines for geo-viewer.
# 5. The height of the mock -up of the socket (I had regretted for a long time that I added DRAW SOCKETRA in general (only aesthetics saves this from removal)).
# 6. A newly created interface through the API now has to go through all existing trees, and look for its "copies" to install it `Default_value`; I simultaneously imitating a classic non-API way.
# 7. Full access on interface panels with all buns. See | 4 |.

#Table (theoretical) of the usefulness of tools in addon trees (by default - useful):
# Vlt
# VPT partially
# VPAT partially
# VMT No?
# Vqmt no
# VRT
# Vst
# Vht
# VMLT
# Vest
# Vlrt
# Vqdt no
# Vict no!
# Vltt
# Vwt
# VLNST No?
# Vrnt

#TODO0VVV Process all combinations in n^3: space_data.tree_type and space_data.edit_tree.bl_idname; classic, lost, and added; tied and not attached to the editor.
# ^ And then the performance of all tools in them. And then check in the existing tree the interaction of a lost socket in a lost nod for all tools.

class TryAndPass():
    def __enter__(self):
        pass
    def __exit__(self, *_):
        return True

#Names within the framework of the code of this addon:
#SK - SOCKET
#SKF-SOCTENT interface
#SKIN - input socket (SKI)
#SKOUT - output socket (SKO)
#SKFIN-input socket interface
#skfout-output socket interface
#skfa - a collection of wood interfaces (Tree.interface.items_tree), including Simrep
#SKFT - the basis of wood interfaces (Tree.interface)
#ND - NOD
#rr - REAROUT
##
#blid - Bl_idname
#blab - Bl_Label
#DNF - IDentifier
##
#Unused variables are named with "_ pulling."

dict_timeAvg = {}
dict_timeOutside = {}
#    with ToTimeNs("aaa"):
class ToTimeNs(): #Giving up. I don't know why large trees lag, but measurements show it is outside of VL.
    def __init__(self, name):
        self.name = name
        tpcn = perf_counter_ns()
        dict_timeOutside[name] = tpcn-dict_timeOutside.setdefault(name, 0)
        dict_timeAvg.setdefault(name, [0, 0])
        self.tmn = tpcn
    def __enter__(self):
        pass
    def __exit__(self, *_):
        tpcn = perf_counter_ns()
        nsExec = tpcn-self.tmn
        list_avg = dict_timeAvg[self.name]
        list_avg[0] += 1
        list_avg[1] += nsExec
        txt1 = "{:,}".format(nsExec).rjust(13)
        txt2 = "{:,}".format(dict_timeOutside[self.name]).rjust(13)
        txt3 = "{:,}".format(int(list_avg[1]/list_avg[0]))
        txt = " ".join(("", self.name, txt1, "~~~", txt2, "===", txt3))
        dict_timeOutside[self.name] = tpcn

#TODO1V6 with an active tool PRTSCR spam in the `Warn console ... pyrna_enum_to_py: ... '171' Matches nom in 'Event'`.

from bpy.app.translations import pgettext_iface as TranslateIface

dict_vlHhTranslations = {}

dict_vlHhTranslations['ru_RU'] = {'author':"ugorek",    'vl':(5,0,0), 'created':"2024.02.29", 'trans':{'a':{}, 'Op':{}}} #self
dict_vlHhTranslations['zh_CN'] = {'author':"chenpaner", 'vl':(4,0,0), 'created':"2023.12.15", 'trans':{'a':{}, 'Op':{}}} #https://github.com/ugorek000/VoronoiLinker/issues/21
#dict_vlHhTranslations['aa_AA'] = #Who will be the second language, and how soon?

for dk in dict_vlHhTranslations:
    exec(dk+f" = '{dk}'") #Revisit if languages with @variantcode ever appear.

class VlTrMapForKey():
    def __init__(self, key, *, tc='a'):
        self.key = key
        self.data = {}
        self.tc = tc
    def __enter__(self):
        return self.data
    def __exit__(self, *_):
        for dk, dv in self.data.items():
            dict_vlHhTranslations[dk]['trans'][self.tc][self.key] = dv

def TxtClsBlabToolSett(cls):
    return cls.bl_label+" tool settings"

list_translationClasses = []

txtAddonVer = ".".join([str(v) for v in bl_info['version']])
txt_addonVerDateCreated = f"Version {txtAddonVer} created {bl_info['created']}"

txt_copySettAsPyScript = "Copy addon settings as .py script"
txt_FloatQuickMath = "Float Quick Math"
txt_VectorQuickMath = "Vector Quick Math"
txt_BooleanQuickMath = "Boolean Quick Math"
txt_ColorQuickMode = "Color Quick Mode"

prefsTran = None

class TranClsItemsUtil():
    def __init__(self, tup_items):
        if type(tup_items[0])==tuple:
            self.data = dict([(li[0], li[1:]) for li in tup_items])
        else:
            self.data = tup_items
    def __getattr__(self, att):
        if type(self.data)==tuple:
            match att:
                case 'name':
                    return self.data[0]
                case 'description':
                    return self.data[1]
            assert False
        else:
            return TranClsItemsUtil(self.data[att]) #`toolProp.ENUM1.name`
    def __getitem__(self, key):
        return TranClsItemsUtil(self.data[key]) #`toolProp['ENUM1'].name`
class TranAnnotFromCls():
    def __init__(self, annot):
        self.annot = annot
    def __getattr__(self, att):
        result = self.annot.keywords[att]
        return result if att!='items' else TranClsItemsUtil(result)
def GetAnnotFromCls(cls, key): #Annotations are where the property definitions hide.
    return TranAnnotFromCls(cls.__annotations__[key])

def GetPrefsRnaProp(att, inx=-1):
    prop = prefsTran.rna_type.properties[att]
    return prop if inx==-1 else getattr(prop,'enum_items')[inx]

dict_toolLangSpecifDataPool = {}

def DisplayMessage(title, text, icon='NONE'):
    def PopupMessage(self, _context):
        self.layout.label(text=text, icon=icon, translate=False)
    bpy.context.window_manager.popup_menu(PopupMessage, title=title, icon='NONE')

def GetSkLabelName(sk):
    return sk.label if sk.label else sk.name
def CompareSkLabelName(sk1, sk2, isIgnoreCase=False):
    if isIgnoreCase:
        return GetSkLabelName(sk1).upper()==GetSkLabelName(sk2).upper()
    else:
        return GetSkLabelName(sk1)==GetSkLabelName(sk2)

def RecrGetNodeFinalLoc(nd):
    return nd.location+RecrGetNodeFinalLoc(nd.parent) if nd.parent else nd.location

def GetListOfNdEnums(nd):
    return [pr for pr in nd.rna_type.properties if not(pr.is_readonly or pr.is_registered)and(pr.type=='ENUM')]

def SelectAndActiveNdOnly(ndTar):
    for nd in ndTar.id_data.nodes:
        nd.select = False
    ndTar.id_data.nodes.active = ndTar
    ndTar.select = True

dict_typeSkToBlid = {
        'SHADER':    'NodeSocketShader',
        'RGBA':      'NodeSocketColor',
        'VECTOR':    'NodeSocketVector',
        'VALUE':     'NodeSocketFloat',
        'STRING':    'NodeSocketString',
        'INT':       'NodeSocketInt',
        'BOOLEAN':   'NodeSocketBool',
        'ROTATION':  'NodeSocketRotation',
        'GEOMETRY':  'NodeSocketGeometry',
        'OBJECT':    'NodeSocketObject',
        'COLLECTION':'NodeSocketCollection',
        'MATERIAL':  'NodeSocketMaterial',
        'TEXTURE':   'NodeSocketTexture',
        'IMAGE':     'NodeSocketImage',
        'CUSTOM':    'NodeSocketVirtual'}
def SkConvertTypeToBlid(sk):
    return dict_typeSkToBlid.get(sk.type, "Vl_Unknow")

set_utilTypeSkFields = {'VALUE', 'RGBA', 'VECTOR', 'INT', 'BOOLEAN', 'ROTATION'}

def IsClassicSk(sk):
    set_classicSocketsBlid = {'NodeSocketShader',  'NodeSocketColor',   'NodeSocketVector','NodeSocketFloat',     'NodeSocketString',  'NodeSocketInt',    'NodeSocketBool',
                              'NodeSocketRotation','NodeSocketGeometry','NodeSocketObject','NodeSocketCollection','NodeSocketMaterial','NodeSocketTexture','NodeSocketImage'}
    if sk.bl_idname=='NodeSocketVirtual':
        return True
    else:
        return SkConvertTypeToBlid(sk) in set_classicSocketsBlid

set_utilEquestrianPortalBlids = {'NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeSimulationInput', 'GeometryNodeSimulationOutput', 'GeometryNodeRepeatInput', 'GeometryNodeRepeatOutput'}

def IsClassicTreeBlid(blid):
    set_quartetClassicTreeBlids = {'ShaderNodeTree','GeometryNodeTree','CompositorNodeTree','TextureNodeTree'}
    return blid in set_quartetClassicTreeBlids


class PieRootData:
    isSpeedPie = False
    pieScale = 0
    pieDisplaySocketTypeInfo = 0
    pieDisplaySocketColor = 0
    pieAlignment = 0
    uiScale = 1.0
def SetPieData(self, toolData, prefs, col):
    def GetPiePref(name):
        return getattr(prefs, self.vlTripleName.lower()+name)
    toolData.isSpeedPie = GetPiePref("PieType")=='SPEED'
    toolData.pieScale = GetPiePref("PieScale") #todo1v6: toolData.prefs already exists, so this can be removed and reworked more cleanly. See also the comment in SolderClsToolNames().
    toolData.pieDisplaySocketTypeInfo = GetPiePref("PieSocketDisplayType")
    toolData.pieDisplaySocketColor = GetPiePref("PieDisplaySocketColor")
    toolData.pieAlignment = GetPiePref("PieAlignment")
    toolData.uiScale = self.uiScale
    toolData.prefs = prefs
    prefs.vaDecorColSkBack = col #Must come before vaDecorColSk; see VaUpdateDecorColSk().
    prefs.vaDecorColSk = col

class VlrtData:
    reprLastSkOut = ""
    reprLastSkIn = ""

def VlrtRememberLastSockets(sko, ski):
    if sko:
        VlrtData.reprLastSkOut = repr(sko)
        #ski without sko is useless for VLRT
        if (ski)and(ski.id_data==sko.id_data):
            VlrtData.reprLastSkIn = repr(ski)
def NewLinkHhAndRemember(sko, ski):
    DoLinkHh(sko, ski) #sko.id_data.links.new(sko, ski)
    VlrtRememberLastSockets(sko, ski)


def GetOpKmi(self, event): #Todo00: is there a more proper concept or approach?
    #An operator can have several call combinations that share the same key in `keymap_items`, so iterate over all of them manually.
    blid = getattr(bpy.types, self.bl_idname).bl_idname
    for li in GetUserKmNe().keymap_items:
        if li.idname==blid:
            #Note: also match by the key itself; modifiers can be identical across several call variants.
            if (li.type==event.type)and(li.shift_ui==event.shift)and(li.ctrl_ui==event.ctrl)and(li.alt_ui==event.alt):
                #Note: two identical hotkeys may exist, but Blender only runs one of them (at least for VL): the first in the list.
                return li #This function also returns only the first one in the list.
def GetSetOfKeysFromEvent(event, isSide=False):
    set_keys = {event.type}
    if event.shift:
        set_keys.add('RIGHT_SHIFT' if isSide else 'LEFT_SHIFT')
    if event.ctrl:
        set_keys.add('RIGHT_CTRL' if isSide else 'LEFT_CTRL')
    if event.alt:
        set_keys.add('RIGHT_ALT' if isSide else 'LEFT_ALT')
    if event.oskey:
        set_keys.add('OSKEY' if isSide else 'OSKEY')
    return set_keys


def FtgGetTargetOrNone(ftg):
    return ftg.tar if ftg else None

def MinFromFtgs(ftg1, ftg2):
    if (ftg1)or(ftg2): #If at least one of them exists.
        if not ftg2: #If one of them doesn't exist,
            return ftg1
        elif not ftg1: #then the choice is unambiguous: the other one.
            return ftg2
        else: #Otherwise pick the nearest.
            return ftg1 if ftg1.dist<ftg2.dist else ftg2
    return None

def CheckUncollapseNodeAndReNext(nd, self, *, cond, flag=None): #Collapsed nodes are a constant source of trouble.
    if (nd.hide)and(cond):
        nd.hide = False #Note: beware of infinite loops in the NextAssignmentTool topology.
        #Alert! type='DRAW_WIN' crashes for some rare trees with collapsed nodes! Worth a bug report if a way to catch it is found.
        bpy.ops.wm.redraw_timer(type='DRAW', iterations=0)
        #todo0: redraw only once if several nodes were uncollapsed in a row; not needed for now. If that happens, the tool's search topology is poor.
        self.NextAssignmentRoot(flag)

class LyAddQuickInactiveCol():
    def __init__(self, where, att='row', align=True, active=False):
        self.ly = getattr(where, att)(align=align)
        self.ly.active = active
    def __enter__(self):
        return self.ly
    def __exit__(self, *_):
        pass

def LyAddLeftProp(where, who, att, active=True):
    #where.prop(who, att); return
    row = where.row()
    row.alignment = 'LEFT'
    row.prop(who, att)
    row.active = active

def LyAddDisclosureProp(where, who, att, *, txt=None, active=True, isWide=False): #Note: cannot span the full width if `where` is a row.
    tgl = getattr(who, att)
    rowMain = where.row(align=True)
    rowProp = rowMain.row(align=True)
    rowProp.alignment = 'LEFT'
    txt = txt if txt else None #+":"*tgl
    rowProp.prop(who, att, text=txt, icon='DISCLOSURE_TRI_DOWN' if tgl else 'DISCLOSURE_TRI_RIGHT', emboss=False)
    rowProp.active = active
    if isWide:
        rowPad = rowMain.row(align=True)
        rowPad.prop(who, att, text=" ", emboss=False)
    return tgl

def LyAddNoneBox(where):
    box = where.box()
    box.label()
    box.scale_y = 0.5
def LyAddHandSplitProp(where, who, att, *, text=None, active=True, returnAsLy=False, forceBoolean=0):
    spl = where.row().split(factor=0.42, align=True)
    spl.active = active
    row = spl.row(align=True)
    row.alignment = 'RIGHT'
    pr = who.rna_type.properties[att]
    isNotBool = pr.type!='BOOLEAN'
    isForceBoolean = not not forceBoolean
    row.label(text=pr.name*(isNotBool^isForceBoolean) if not text else text)
    if (not active)and(pr.type=='FLOAT')and(pr.subtype=='COLOR'):
        LyAddNoneBox(spl)
    else:
        if not returnAsLy:
            txt = "" if forceBoolean!=2 else ("True" if getattr(who, att) else "False")
            spl.prop(who, att, text=txt if isNotBool^isForceBoolean else None)
        else:
            return spl

def LyAddNiceColorProp(where, who, att, align=False, txt="", ico='NONE', decor=3):
    rowCol = where.row(align=align)
    rowLabel = rowCol.row()
    rowLabel.alignment = 'LEFT'
    rowLabel.label(text=txt if txt else TranslateIface(who.rna_type.properties[att].name)+":")
    rowLabel.active = decor%2
    rowProp = rowCol.row()
    rowProp.alignment = 'EXPAND'
    rowProp.prop(who, att, text="", icon=ico)
    rowProp.active = decor//2%2

def LyAddKeyTxtProp(where, prefs, att):
    rowProp = where.row(align=True)
    LyAddNiceColorProp(rowProp, prefs, att)
    #Todo0: unclear how to use prop events here; outside help would be welcome.
    with LyAddQuickInactiveCol(rowProp) as row:
        row.operator('wm.url_open', text="", icon='URL').url="https://docs.blender.org/api/current/bpy_types_enum_items/event_type_items.html#:~:text="+getattr(prefs, att)

def LyAddLabeledBoxCol(where, *, text="", active=False, scale=1.0, align=True):
    colMain = where.column(align=True)
    box = colMain.box()
    box.scale_y = 0.5
    row = box.row(align=True)
    row.alignment = 'CENTER'
    row.label(text=text)
    row.active = active
    box = colMain.box()
    box.scale_y = scale
    return box.column(align=align)

def LyAddTxtAsEtb(where, txt):
    row = where.row(align=True)
    row.label(icon='ERROR')
    col = row.column(align=True)
    for li in txt.split("\n")[:-1]:
        col.label(text=li, translate=False)
def LyAddEtb(where): #"Fixing bugs? No, only finding them."
    import traceback
    LyAddTxtAsEtb(where, traceback.format_exc())

def PowerArr4(arr, *, pw=1/2.2): #def PowerArrToVec(arr, *, pw=1/2.2): return Vec(map(lambda a: a**pw, arr))
    return (arr[0]**pw, arr[1]**pw, arr[2]**pw, arr[3]**pw)

def OpaqueCol3Tup4(col, *, al=1.0):
    return (col[0], col[1], col[2], al)
def MaxCol4Tup4(col):
    return (max(col[0], 0), max(col[1], 0), max(col[2], 0), max(col[3], 0))
def GetSkColorRaw(sk):
    if sk.bl_idname=='NodeSocketUndefined':
        return (1.0, 0.2, 0.2, 1.0)
    elif hasattr(sk,'draw_color'):
        return sk.draw_color(bpy.context, sk.node) #Note: if all `bpy.` usages are ever removed in favor of explicit contexts, think about this first.
    elif hasattr(sk,'draw_color_simple'):
        return sk.draw_color_simple()
    else:
        return (1, 0, 1, 1)
def GetSkColSafeTup4(sk): #Ignore socket alpha; also discard negative values that addon sockets may have.
    return OpaqueCol3Tup4(MaxCol4Tup4(GetSkColorRaw(sk)))
dict_skTypeHandSolderingColor = { #For VQMT.
    'BOOLEAN':    (0.800000011920929,   0.6499999761581421,  0.8399999737739563,  1.0),
    'COLLECTION': (0.9599999785423279,  0.9599999785423279,  0.9599999785423279,  1.0),
    'RGBA':       (0.7799999713897705,  0.7799999713897705,  0.1599999964237213,  1.0),
    'VALUE':      (0.6299999952316284,  0.6299999952316284,  0.6299999952316284,  1.0),
    'GEOMETRY':   (0.0,                 0.8399999737739563,  0.6399999856948853,  1.0),
    'IMAGE':      (0.38999998569488525, 0.2199999988079071,  0.38999998569488525, 1.0),
    'INT':        (0.3499999940395355,  0.550000011920929,   0.36000001430511475, 1.0),
    'MATERIAL':   (0.9200000166893005,  0.46000000834465027, 0.5099999904632568,  1.0),
    'OBJECT':     (0.9300000071525574,  0.6200000047683716,  0.36000001430511475, 1.0),
    'ROTATION':   (0.6499999761581421,  0.38999998569488525, 0.7799999713897705,  1.0),
    'SHADER':     (0.38999998569488525, 0.7799999713897705,  0.38999998569488525, 1.0),
    'STRING':     (0.4399999976158142,  0.699999988079071,   1.0,                 1.0),
    'TEXTURE':    (0.6200000047683716,  0.3100000023841858,  0.6399999856948853,  1.0),
    'VECTOR':     (0.38999998569488525, 0.38999998569488525, 0.7799999713897705,  1.0),
    'CUSTOM':     (0.20000000298023224, 0.20000000298023224, 0.20000000298023224, 1.0) }
for dk, dv in dict_skTypeHandSolderingColor.items():
    dict_skTypeHandSolderingColor[dk] = PowerArr4(dv, pw=2.2)

class SoldThemeCols:
    dict_mapNcAtt = {0: 'input_node',        1:  'output_node',  3: 'color_node',
                     4: 'vector_node',       5:  'filter_node',  6: 'group_node',
                     8: 'converter_node',    9:  'matte_node',   10:'distor_node',
                     12:'pattern_node',      13: 'texture_node', 32:'script_node',
                     33:'group_socket_node', 40: 'shader_node',  41:'geometry_node',
                     42:'attribute_node',    100:'layout_node'}
def SolderThemeCols(themeNe):
    def GetNiceColNone(col4):
        return Col4(PowerArr4(col4, pw=1/1.75))
        #return Col4(col4)*1.5
    def MixThCol(col1, col2, fac=0.4): #\source\blender\editors\space_node\node_draw.cc : node_draw_basis() : "Header"
        return col1*(1-fac)+col2*fac
    SoldThemeCols.node_backdrop4 = Col4(themeNe.node_backdrop)
    SoldThemeCols.node_backdrop4pw = GetNiceColNone(SoldThemeCols.node_backdrop4) #For Ctrl-F: used below via `+"4pw"`.
    for pr in themeNe.bl_rna.properties:
        dnf = pr.identifier
        if dnf.endswith("_node"):
            col4 = MixThCol(SoldThemeCols.node_backdrop4, Col4(OpaqueCol3Tup4(getattr(themeNe, dnf))))
            setattr(SoldThemeCols, dnf+"4", col4)
            setattr(SoldThemeCols, dnf+"4pw", GetNiceColNone(col4))
            setattr(SoldThemeCols, dnf+"3", Vec(col4[:3])) #For vptRvEeIsSavePreviewResults.
def GetNdThemeNclassCol(ndTar):
    if ndTar.bl_idname=='ShaderNodeMix':
        match ndTar.data_type:
            case 'RGBA':   return SoldThemeCols.color_node4pw
            case 'VECTOR': return SoldThemeCols.vector_node4pw
            case _:        return SoldThemeCols.converter_node4pw
    else:
        return getattr(SoldThemeCols, SoldThemeCols.dict_mapNcAtt.get(GetNodeClassSafe(ndTar), 'node_backdrop')+"4pw")

def GetBlackAlphaFromCol(col, *, pw):
    return ( 1.0-max(max(col[0], col[1]), col[2]) )**pw

tup_whiteCol4 = (1.0, 1.0, 1.0, 1.0)

class VlDrawData():
    shaderLine = None
    shaderArea = None
    worldZoom = 0.0
    def DrawPathLL(self, vpos, vcol, *, wid):
        gpu.state.blend_set('ALPHA') #Drawing text resets the alpha blend state, so it is set every time.
        self.shaderLine.bind()
        self.shaderLine.uniform_float('lineWidth', wid)
        self.shaderLine.uniform_float('viewportSize', gpu.state.viewport_get()[2:4])
        gpu_extras.batch.batch_for_shader(self.shaderLine, type='LINE_STRIP', content={'pos':vpos, 'color':vcol}).draw(self.shaderLine)
    def DrawAreaFanLL(self, vpos, col):
        gpu.state.blend_set('ALPHA')
        self.shaderArea.bind()
        self.shaderArea.uniform_float('color', col)
        #todo2v6: find out how to smooth polygons as well.
        gpu_extras.batch.batch_for_shader(self.shaderArea, type='TRI_FAN', content={'pos':vpos}).draw(self.shaderArea)
    def VecUiViewToReg(self, vec):
        vec = vec*self.uiScale
        return Vec2( self.view_to_region(vec.x, vec.y, clip=False) )
    ##
    def DrawRectangle(self, bou1, bou2, col):
        self.DrawAreaFanLL(( (bou1[0],bou1[1]), (bou2[0],bou1[1]), (bou2[0],bou2[1]), (bou1[0],bou2[1]) ), col)
    def DrawCircle(self, loc, rad, *, resl=54, col=tup_whiteCol4):
        #The first vertex is in the center, the rest around it, so smoothing artifacts radiate nicely from the center instead of leaning to one side.
        self.DrawAreaFanLL(( (loc[0],loc[1]), *[ (loc[0]+rad*cos(cyc*2.0*pi/resl), loc[1]+rad*sin(cyc*2.0*pi/resl)) for cyc in range(resl+1) ] ), col)
    def DrawRing(self, pos, rad, *, wid, resl=16, col=tup_whiteCol4, spin=0.0):
        vpos = tuple( ( rad*cos(cyc*2*pi/resl+spin)+pos[0], rad*sin(cyc*2*pi/resl+spin)+pos[1] ) for cyc in range(resl+1) )
        self.DrawPathLL(vpos, (col,)*(resl+1), wid=wid)
    def DrawWidePoint(self, loc, *, radHh, col1=Col4(tup_whiteCol4), col2=tup_whiteCol4, resl=54):
        colFacOut = Col4((0.5, 0.5, 0.5, 0.4))
        self.DrawCircle(loc, radHh+3.0, resl=resl, col=col1*colFacOut)
        self.DrawCircle(loc, radHh,     resl=resl, col=col1*colFacOut)
        self.DrawCircle(loc, radHh/1.5, resl=resl, col=col2)
    def __init__(self, context, cursorLoc, uiScale, prefs):
        self.shaderLine = gpu.shader.from_builtin('POLYLINE_SMOOTH_COLOR')
        self.shaderArea = gpu.shader.from_builtin('UNIFORM_COLOR')
        #self.shaderLine.uniform_float('lineSmooth', True) #Not needed, True by default.
        self.fontId = blf.load(prefs.dsFontFile) #The font must be set constantly so it doesn't disappear when the theme changes.
        ##
        self.whereActivated = context.space_data
        self.uiScale = uiScale
        self.view_to_region = context.region.view2d.view_to_region
        self.cursorLoc = cursorLoc
        ##
        for pr in prefs.bl_rna.properties:
            if pr.identifier.startswith("ds"):
                setattr(self, pr.identifier, getattr(prefs, pr.identifier))
        match prefs.dsDisplayStyle:
            case 'CLASSIC':    self.dsFrameDisplayType = 2
            case 'SIMPLIFIED': self.dsFrameDisplayType = 1
            case 'ONLY_TEXT':  self.dsFrameDisplayType = 0
        ##
        self.dsUniformColor = Col4(PowerArr4(self.dsUniformColor))
        self.dsUniformNodeColor = Col4(PowerArr4(self.dsUniformNodeColor))
        self.dsCursorColor = Col4(PowerArr4(self.dsCursorColor))

def DrawWorldStick(drata, pos1, pos2, col1, col2):
    drata.DrawPathLL( (drata.VecUiViewToReg(pos1), drata.VecUiViewToReg(pos2)), (col1, col2), wid=drata.dsLineWidth )
def DrawVlSocketArea(drata, sk, bou, col):
    loc = RecrGetNodeFinalLoc(sk.node)
    pos1 = drata.VecUiViewToReg(Vec2( (loc.x,               bou[0]) ))
    pos2 = drata.VecUiViewToReg(Vec2( (loc.x+sk.node.width, bou[1]) ))
    if drata.dsIsColoredSkArea:
        col[3] = drata.dsSocketAreaAlpha #Note: an opaque color always arrives here, so it can be overwritten instead of multiplied.
    else:
        col = drata.dsUniformColor
    drata.DrawRectangle(pos1, pos2, col)
def DrawVlWidePoint(drata, loc, *, col1=Col4(tup_whiteCol4), col2=tup_whiteCol4, resl=54, forciblyCol=False): #"forciblyCol" is only needed for DrawDebug.
    if not(drata.dsIsColoredPoint or forciblyCol):
        col1 = col2 = drata.dsUniformColor
    drata.DrawWidePoint(drata.VecUiViewToReg(loc), radHh=( (6*drata.dsPointScale*drata.worldZoom)**2+10 )**0.5, col1=col1, col2=col2, resl=resl)

def DrawMarker(drata, loc, col, *, style):
    fac = GetBlackAlphaFromCol(col, pw=1.5)*0.625 #todo1v6: colors between bright and black look unaesthetic; needs a fix.
    colSh = (fac, fac, fac, 0.5) #Shadow
    colHl = (0.65, 0.65, 0.65, max(max(col[0],col[1]),col[2])*0.9/(3.5, 5.75, 4.5)[style]) #Transparent white outline
    colMt = (col[0], col[1], col[2], 0.925) #Colored base
    resl = (16, 16, 5)[style]
    ##
    drata.DrawRing((loc[0]+1.5, loc[1]+3.5), 9.0, wid=3.0, resl=resl, col=colSh)
    drata.DrawRing((loc[0]-3.5, loc[1]-5.0), 9.0, wid=3.0, resl=resl, col=colSh)
    def DrawMarkerBacklight(spin, col):
        resl = (16, 4, 16)[style]
        drata.DrawRing((loc[0],     loc[1]+5.0), 9.0, wid=3.0, resl=resl, col=col, spin=spin)
        drata.DrawRing((loc[0]-5.0, loc[1]-3.5), 9.0, wid=3.0, resl=resl, col=col, spin=spin)
    DrawMarkerBacklight(pi/resl, colHl) #The marker is drawn with "holey pixel" artifacts; work around them by drawing twice with a rotation.
    DrawMarkerBacklight(0.0,     colHl) #Because of that the white outline alpha must be halved.
    drata.DrawRing((loc[0],     loc[1]+5.0), 9.0, wid=1.0, resl=resl, col=colMt)
    drata.DrawRing((loc[0]-5.0, loc[1]-3.5), 9.0, wid=1.0, resl=resl, col=colMt)
def DrawVlMarker(drata, loc, *, ofsHh, col):
    vec = drata.VecUiViewToReg(loc)
    dir = 1 if ofsHh[0]>0 else -1
    ofsX = dir*( (20*drata.dsIsDrawText+drata.dsDistFromCursor)*1.5+drata.dsFrameOffset )+4
    col = col if drata.dsIsColoredMarker else drata.dsUniformColor
    DrawMarker(drata, (vec[0]+ofsHh[0]+ofsX, vec[1]+ofsHh[1]), col, style=drata.dsMarkerStyle)

def DrawFramedText(drata, pos1, pos2, txt, *, siz, adj, colTx, colFr, colBg):
    pos1x = ps1x = pos1[0]
    pos1y = ps1y = pos1[1]
    pos2x = ps2x = pos2[0]
    pos2y = ps2y = pos2[1]
    blur = 5
    #Text frame:
    match drata.dsFrameDisplayType:
        case 2: #Fancy frame
            gradResl = 12
            gradStripHei = (pos2y-pos1y)/gradResl
            #Background with gradient transparency:
            LFx = lambda x,a,b: ((x+b)/(b+1))**0.6*(1-a)+a
            for cyc in range(gradResl):
                drata.DrawRectangle( (pos1x, pos1y+cyc*gradStripHei),
                                     (pos2x, pos1y+cyc*gradStripHei+gradStripHei),
                                     (colBg[0]/2, colBg[1]/2, colBg[2]/2, LFx(cyc/gradResl,0.2,0.05)*colBg[3]) )
            #Bright main outline:
            drata.DrawPathLL((pos1, (pos2x,pos1y), pos2, (pos1x,pos2y), pos1), (colFr,)*5, wid=1.0) #Warning: if colFr[0]==-1 the result contains complex numbers. Unclear why.
            #Additional soft outline (with corners) for extra polish:
            ps1x += .25
            ps1y += .25
            ps2x -= .25
            ps2y -= .25
            ofs = 2.0
            vpos = (  (ps1x, ps1y-ofs),  (ps2x, ps1y-ofs),  (ps2x+ofs, ps1y),  (ps2x+ofs, ps2y),
                      (ps2x, ps2y+ofs),  (ps1x, ps2y+ofs),  (ps1x-ofs, ps2y),  (ps1x-ofs, ps1y),  (ps1x, ps1y-ofs)  )
            drata.DrawPathLL( vpos, ((colFr[0], colFr[1], colFr[2], 0.375),)*9, wid=1.0)
        case 1: #For those who dislike the fancy frame.
            drata.DrawRectangle( (pos1x, pos1y), (pos2x, pos2y), (colBg[0]/2.4, colBg[1]/2.4, colBg[2]/2.4, 0.8*colBg[3]) )
            drata.DrawPathLL((pos1, (pos2x,pos1y), pos2, (pos1x,pos2y), pos1), ((0.1, 0.1, 0.1, 0.95),)*5, wid=1.0)
    #Text:
    fontId = drata.fontId
    blf.size(fontId, siz)
    dim = blf.dimensions(fontId, txt)
    cen = ( (pos1x+pos2x)/2, (pos1y+pos2y)/2 )
    blf.position(fontId, cen[0]-dim[0]/2, cen[1]+adj, 0)
    blf.enable(fontId, blf.SHADOW)
    #Highlight for dark sockets:
    blf.shadow_offset(fontId, 1, -1)
    blf.shadow(fontId, blur, 1.0, 1.0, 1.0, GetBlackAlphaFromCol(colTx, pw=3.0)*0.75)
    blf.color(fontId, 0.0, 0.0, 0.0, 0.0)
    blf.draw(fontId, txt)
    #The text itself:
    if drata.dsIsAllowTextShadow:
        col = drata.dsShadowCol
        blf.shadow_offset(fontId, drata.dsShadowOffset[0], drata.dsShadowOffset[1])
        blf.shadow(fontId, (0, 3, 5)[drata.dsShadowBlur], col[0], col[1], col[2], col[3])
    else:
        blf.disable(fontId, blf.SHADOW)
    blf.color(fontId, colTx[0], colTx[1], colTx[2], 1.0)
    blf.draw(fontId, txt)
    return (pos2x-pos1x, pos2y-pos1y)

def DrawWorldText(drata, pos, ofsHh, text, *, colText, colBg, fontSizeOverwrite=0): #fontSizeOverwrite is only needed for vptRvEeSksHighlighting.
    siz = drata.dsFontSize*(not fontSizeOverwrite)+fontSizeOverwrite
    blf.size(drata.fontId, siz)
    #Height is not computed from the actual text, otherwise every frame would have a different height.
    #The special character covers the maximum height in the general case; the other characters are for special fonts that may be taller than "█".
    dimDb = (blf.dimensions(drata.fontId, text)[0], blf.dimensions(drata.fontId, "█GJKLPgjklp!?")[1])
    pos = drata.VecUiViewToReg(pos)
    frameOffset = drata.dsFrameOffset
    ofsGap = 10
    pos = (pos[0]-(dimDb[0]+frameOffset+ofsGap)*(ofsHh[0]<0)+(frameOffset+1)*(ofsHh[0]>-1), pos[1]+frameOffset)
    #Not entirely sure how this works anymore, but it works, so leave it alone:
    placePosY = round( (dimDb[1]+frameOffset*2)*ofsHh[1] ) #Without rounding, horizontal lines lose their crispness.
    pos1 = (pos[0]+ofsHh[0]-frameOffset,               pos[1]+placePosY-frameOffset)
    pos2 = (pos[0]+ofsHh[0]+ofsGap+dimDb[0]+frameOffset, pos[1]+placePosY+dimDb[1]+frameOffset)
    ##
    return DrawFramedText(drata, pos1, pos2, text, siz=siz, adj=dimDb[1]*drata.dsManualAdjustment, colTx=PowerArr4(colText, pw=1/1.975), colFr=PowerArr4(colBg, pw=1/1.5), colBg=colBg)

def DrawVlSkText(drata, pos, ofsHh, ftg, *, fontSizeOverwrite=0): #Note: `pos` is always for drata.cursorLoc, but see vptRvEeSksHighlighting.
    if not drata.dsIsDrawText:
        return (1, 0) #'1' preserves the direction information for marker positions.
    if drata.dsIsColoredText:
        colText = GetSkColSafeTup4(ftg.tar)
        colBg = MaxCol4Tup4(GetSkColorRaw(ftg.tar))
    else:
        colText = colBg = drata.dsUniformColor
    return DrawWorldText(drata, pos, ofsHh, ftg.soldText, colText=colText, colBg=colBg, fontSizeOverwrite=fontSizeOverwrite)

def DrawDebug(self, drata):
    def DebugTextDraw(pos, txt, r, g, b):
        blf.size(0,18)
        blf.position(0, pos[0]+10,pos[1], 0)
        blf.color(0, r,g,b,1.0)
        blf.draw(0, txt)
    DebugTextDraw(drata.VecUiViewToReg(drata.cursorLoc), "Cursor position here.", 1, 1, 1)
    if not self.tree:
        return
    col = Col4((1.0, 0.5, 0.5, 1.0))
    list_ftgNodes = self.ToolGetNearestNodes()
    if not list_ftgNodes:
        return
    DrawWorldStick(drata, drata.cursorLoc, list_ftgNodes[0].pos, col, col)
    for cyc, li in enumerate(list_ftgNodes):
        DrawVlWidePoint(drata, li.pos, col1=col, col2=col, resl=4, forciblyCol=True)
        DebugTextDraw(drata.VecUiViewToReg(li.pos), str(cyc)+" Node goal here", col.x, col.y, col.z)
    list_ftgSksIn, list_ftgSksOut = self.ToolGetNearestSockets(list_ftgNodes[0].tar)
    if list_ftgSksIn:
        col = Col4((0.5, 1, 0.5, 1))
        DrawVlWidePoint(drata, list_ftgSksIn[0].pos, col1=col, col2=col, resl=4, forciblyCol=True)
        DebugTextDraw(drata.VecUiViewToReg(list_ftgSksIn[0].pos), "Nearest socketIn here", 0.5, 1, 0.5)
    if list_ftgSksOut:
        col = Col4((0.5, 0.5, 1, 1))
        DrawVlWidePoint(drata, list_ftgSksOut[0].pos, col1=col, col2=col, resl=4, forciblyCol=True)
        DebugTextDraw(drata.VecUiViewToReg(list_ftgSksOut[0].pos), "Nearest socketOut here", 0.75, 0.75, 1)

def TemplateDrawNodeFull(drata, ftgNd, *, side=1): #Template reworked; it now resembles all the others and no longer is spaghetti code.
    #todo1v6: the template handles only one ftg and has no layering; two calls would draw the dot and stick of one over the text of the other.
    if ftgNd:
        ndTar = ftgNd.tar
        if drata.dsIsColoredNodes: #Nodes now have a color, thanks to ctypes.
            colLn = GetNdThemeNclassCol(ndTar)
            colPt = colLn
            colTx = colLn
        else:
            colUnc = drata.dsUniformNodeColor
            colLn = colUnc if drata.dsIsColoredLine else drata.dsUniformColor
            colPt = colUnc if drata.dsIsColoredPoint else drata.dsUniformColor
            colTx = colUnc if drata.dsIsColoredText else drata.dsUniformColor
        if drata.dsIsDrawLine:
            DrawWorldStick(drata, drata.cursorLoc, ftgNd.pos, colLn, colLn)
        if drata.dsIsDrawPoint:
            DrawVlWidePoint(drata, ftgNd.pos, col1=colPt, col2=colPt)
        if (drata.dsIsDrawText)and(drata.dsIsDrawNodeNameLabel):
            DrawWorldText(drata, drata.cursorLoc, (drata.dsDistFromCursor*side, -0.5), ndTar.label if ndTar.label else ndTar.bl_rna.name, colText=colTx, colBg=colTx)
    elif drata.dsIsDrawPoint:
        col = tup_whiteCol4 #The only remaining undefined color. 'dsCursorColor' doesn't fit here by design (the whole addon is about sockets).
        DrawVlWidePoint(drata, drata.cursorLoc, col1=Col4(col), col2=col)

#High-level drawing template for sockets. The name now contains "Sk" since nodes are fully part of VL.
#Much nicer to use than the old versions' approach.
def TemplateDrawSksToolHh(drata, *args_ftgSks, sideMarkHh=1, isDrawText=True, isClassicFlow=False, isDrawMarkersMoreTharOne=False): #Template reworked.
    def GetPosFromFtg(ftg):
        return ftg.pos+Vec2((drata.dsPointOffsetX*ftg.dir, 0.0))
    list_ftgSks = [ar for ar in args_ftgSks if ar]
    cursorLoc = drata.cursorLoc
    #No targets
    if not list_ftgSks: #The template can be used just for the now-nonexistent DrawDoubleNone() by passing `None, None` in args_ftgSks.
        col = drata.dsCursorColor if drata.dsIsColoredPoint else drata.dsUniformColor
        isPair = length(args_ftgSks)==2
        vec = Vec2((drata.dsPointOffsetX*0.75, 0)) if (isPair)and(isClassicFlow) else Vec2((0.0, 0.0))
        if (isPair)and(drata.dsIsDrawLine)and(drata.dsIsAlwaysLine):
            DrawWorldStick(drata, cursorLoc-vec, cursorLoc+vec, col, col)
        if drata.dsIsDrawPoint:
            DrawVlWidePoint(drata, cursorLoc-vec, col1=col, col2=col)
            if (isPair)and(isClassicFlow):
                DrawVlWidePoint(drata, cursorLoc+vec, col1=col, col2=col)
        return
    #Classic flow line
    if (isClassicFlow)and(drata.dsIsDrawLine)and(length(list_ftgSks)==2):
        ftg1 = list_ftgSks[0]
        ftg2 = list_ftgSks[1]
        if ftg1.dir*ftg2.dir<0: #For VMLT, to avoid drawing for two sockets that ended up on the same side.
            if drata.dsIsColoredLine:
                col1 = GetSkColSafeTup4(ftg1.tar)
                col2 = GetSkColSafeTup4(ftg2.tar)
            else:
                col1 = col2 = drata.dsUniformColor
            DrawWorldStick(drata, GetPosFromFtg(ftg1), GetPosFromFtg(ftg2), col1, col2)
    #Main part:
    isOne = length(list_ftgSks)==1
    for ftg in list_ftgSks:
        if (drata.dsIsDrawLine)and( (not isClassicFlow)or(isOne and drata.dsIsAlwaysLine) ):
            if drata.dsIsColoredLine:
                col1 = GetSkColSafeTup4(ftg.tar)
                col2 = drata.dsCursorColor if (isOne+(drata.dsCursorColorAvailability-1))>0 else col1
            else:
                col1 = col2 = drata.dsUniformColor
            DrawWorldStick(drata, GetPosFromFtg(ftg), cursorLoc, col1, col2)
        if drata.dsIsDrawSkArea:
            DrawVlSocketArea(drata, ftg.tar, ftg.boxHeiBound, Col4(GetSkColSafeTup4(ftg.tar)))
        if drata.dsIsDrawPoint:
            DrawVlWidePoint(drata, GetPosFromFtg(ftg), col1=Col4(MaxCol4Tup4(GetSkColorRaw(ftg.tar))), col2=Col4(GetSkColSafeTup4(ftg.tar)))
    #Text
    if isDrawText: #Text must be above everything else.
        list_ftgSksIn = [ftg for ftg in list_ftgSks if ftg.dir<0]
        list_ftgSksOut = [ftg for ftg in list_ftgSks if ftg.dir>0]
        soldOverrideDir = abs(sideMarkHh)>1 and (1 if sideMarkHh>0 else -1)
        for list_ftgs in list_ftgSksIn, list_ftgSksOut: #Accumulate: this removed the spaghetti code.
            hig = length(list_ftgs)-1
            for cyc, ftg in enumerate(list_ftgs):
                ofsY = 0.75*hig-1.5*cyc
                dir = soldOverrideDir if soldOverrideDir else ftg.dir*sideMarkHh
                frameDim = DrawVlSkText(drata, cursorLoc, (drata.dsDistFromCursor*dir, ofsY-0.5), ftg)
                if (drata.dsIsDrawMarker)and( (ftg.tar.vl_sold_is_final_linked_cou)and(not isDrawMarkersMoreTharOne)or(ftg.tar.vl_sold_is_final_linked_cou>1) ):
                    DrawVlMarker(drata, cursorLoc, ofsHh=(frameDim[0]*dir, frameDim[1]*ofsY), col=GetSkColSafeTup4(ftg.tar))
    #Point under the cursor for the classic flow
    if (isClassicFlow and isOne)and(drata.dsIsDrawPoint):
        DrawVlWidePoint(drata, cursorLoc, col1=drata.dsCursorColor, col2=drata.dsCursorColor)

#Todo0SF: "skipped frames" problem! Debug, Collapse, Alt, and everywhere else.

class TestDraw:
    @classmethod
    def GetNoise(cls, w):
        from mathutils.noise import noise
        return noise((cls.time, w, cls.rand))
    @classmethod
    def Toggle(cls, context, tgl):
        import random
        stNe = bpy.types.SpaceNodeEditor
        if tgl:
            cls.rand = random.random()*32.0
            cls.time = 0.0
            cls.state = [0.5, 0.5, 0.5, 0.5]
            stNe.nsReg = stNe.nsReg if hasattr(stNe,'nsReg') else -2
            stNe.nsCur = stNe.nsReg
            stNe.handle = stNe.draw_handler_add(cls.CallbackDrawTest, (context,), 'WINDOW', 'POST_PIXEL')
        elif hasattr(stNe,'handle'):
            stNe.draw_handler_remove(stNe.handle, 'WINDOW')
            del stNe.handle
            del stNe.nsCur
            del stNe.nsReg
    @classmethod
    def CallbackDrawTest(cls, context):
        from math import atan2
        stNe = bpy.types.SpaceNodeEditor
        if stNe.nsCur!=stNe.nsReg:
            #Turn off and on again:
            Prefs().dsIsTestDrawing = False
            #Odd topology!
            Prefs().dsIsTestDrawing = True
            return #Not sure whether the return is required.
        drata = VlDrawData(context, context.space_data.cursor_location, context.preferences.system.dpi/72, Prefs())
        cls.ctView2d = View2D.GetFields(context.region.view2d)
        drata.worldZoom = cls.ctView2d.GetZoom()
        ##
        for cyc in range(4):
            noise = cls.GetNoise(cyc)
            fac = 1.0# if cyc<4 else (1.0 if noise>0 else cls.state[cyc])
            cls.state[cyc] = min(max(cls.state[cyc]+noise, 0.0), 1.0)*fac
        ##
        drata.DrawPathLL(( (0,0),(1000,1000) ), (tup_whiteCol4, tup_whiteCol4), wid=0.0)
        for cycWid in range(9):
            ofsWid = cycWid*45
            for cycAl in range(4):
                col = (1,1,1,.25*(1+cycAl))
                ofsAl = cycAl*8
                for cyc5 in range(2):
                    ofs5x = 65*cyc5
                    ofs5y = 0.5*cyc5
                    drata.DrawPathLL(( (100+ofs5x,100+ofsWid+ofsAl+ofs5y),(165+ofs5x,100+ofsWid+ofsAl+ofs5y) ), (col, col), wid=0.5*(1+cycWid))
        ##
        col = Col4(cls.state)
        drata.cursorLoc = context.space_data.cursor_location
        cursorReg = drata.VecUiViewToReg(drata.cursorLoc)
        vec = cursorReg-Vec2((500,500))
        drata.DrawRing((500,500), vec.length, wid=cursorReg.x/200, resl=max(3, int(cursorReg.y/20)), col=tup_whiteCol4, spin=pi/2-atan2(vec.x, vec.y))
        #Mess:
        center = Vec2((context.region.width/2, context.region.height/2))
        txt = "a.¯\_(- _-)_/¯"
        DrawFramedText(drata, (300,300), (490,330), txt, siz=24, adj=(555-525)*-.2, colTx=tup_whiteCol4, colFr=tup_whiteCol4, colBg=tup_whiteCol4)
        txt = bpy.context.window_manager.clipboard
        txt = txt[0] if txt else "a."
        DrawFramedText(drata, (375,170), (400,280), txt, siz=24, adj=0, colTx=tup_whiteCol4, colFr=tup_whiteCol4, colBg=tup_whiteCol4)
        DrawFramedText(drata, (410,200), (435,250), txt, siz=24, adj=0, colTx=tup_whiteCol4, colFr=tup_whiteCol4, colBg=tup_whiteCol4)
        #DrawFramedText(drata, (445,200), (470,250), txt, siz=24, adj=0, colTx=tup_whiteCol4, colFr=tup_whiteCol4, colBg=tup_whiteCol4)
        loc = context.space_data.edit_tree.view_center
        col2 = col.copy()
        col2.w = max(0, (cursorReg.y-center.y/2)/150)
        DrawWorldText(drata, loc, (-1, 2), "█GJKLPgjklp!?", colText=col, colBg=col)
        DrawWorldText(drata, loc, (-1, .33), "abcdefghijklmnopqrstuvwxyz", colText=tup_whiteCol4, colBg=col)
        DrawWorldText(drata, loc, (0, -.33), "ABCDEFGHIJKLMNOPQRSTUVWXYZ", colText=col2, colBg=col2)
        vec = Vec2((0,-192/drata.worldZoom))
        DrawWorldText(drata, loc+vec, (0, 0), "абфуabfy", colText=col, colBg=col)
        DrawWorldText(drata, loc+vec, (200, 0), "аa", colText=col, colBg=col)
        DrawWorldText(drata, loc+vec, (300, 0), "абab", colText=col, colBg=col)
        DrawWorldText(drata, loc+vec, (500, 0), "ауay", colText=col, colBg=col)
        DrawMarker(drata, center+Vec2((-50,-60)), col, style=0)
        DrawMarker(drata, center+Vec2((-100,-60)), col, style=1)
        DrawMarker(drata, center+Vec2((-150,-60)), col, style=2)
        drata.DrawPathLL( (center+Vec2((0,-60)), center+Vec2((100,-60))), (OpaqueCol3Tup4(col), OpaqueCol3Tup4(col)), wid=drata.dsLineWidth )
        drata.DrawPathLL( (center+Vec2((100,-60)), center+Vec2((200,-60))), (OpaqueCol3Tup4(col), OpaqueCol3Tup4(col, al=0.0)), wid=drata.dsLineWidth )
        drata.DrawWidePoint(center+Vec2((0,-60)), radHh=( (6*drata.dsPointScale+1)**2+10 )**0.5, col1=Col4(OpaqueCol3Tup4(col)), col2=Col4(OpaqueCol3Tup4(col)))
        drata.DrawWidePoint(center+Vec2((100,-60)), radHh=( (6*drata.dsPointScale+1)**2+10 )**0.5, col1=col, col2=Col4(OpaqueCol3Tup4(col)))
        import gpu_extras.presets; gpu_extras.presets.draw_circle_2d((256,256),(1,1,1,1),10)
        ##
        cls.time += 0.01
        bpy.context.space_data.backdrop_zoom = bpy.context.space_data.backdrop_zoom #Works. Is there a more direct way? The usual area.tag_redraw() does not seem to work here.

class VoronoiOpTool(bpy.types.Operator):
    bl_options = {'UNDO'} #Manually created links support undo, so VL is expected to as well (for all tools).
    @classmethod
    def poll(cls, context):
        return context.area.type=='NODE_EDITOR' #Not sure why this is needed, but keep it.

class VoronoiToolFillers: #-1
    usefulnessForCustomTree = None
    usefulnessForUndefTree = None
    usefulnessForNoneTree = None
    canDrawInAddonDiscl = None
    canDrawInAppearance = None
    def CallbackDrawTool(self, drata): pass
    def NextAssignmentTool(self, isFirstActivation, prefs, tree): pass
    def ModalTool(self, event, prefs): pass
    #def MatterPurposePoll(self): return None
    def MatterPurposeTool(self, event, prefs, tree): pass
    def InitToolPre(self, event): return {}
    def InitTool(self, event, prefs, tree): return {}
    @staticmethod
    def LyDrawInAddonDiscl(col, prefs): pass

class VoronoiToolRoot(VoronoiOpTool, VoronoiToolFillers): #0
    usefulnessForUndefTree = False
    usefulnessForNoneTree = False
    canDrawInAddonDiscl = True
    canDrawInAppearance = False
    #Clicking always happens in the node tree editor, so for all tools
    isPassThrough: bpy.props.BoolProperty(name="Pass through node selecting", default=False, description="Clicking over a node activates selection, not the tool")
    def CallbackDrawRoot(self, drata, context):
        if drata.whereActivated!=context.space_data: #Needed so drawing happens only in the active editor, not in every editor showing the same tree.
            return
        drata.worldZoom = self.ctView2d.GetZoom() #Fetched every time because of EdgePan and the mouse wheel. Previously a one-time assignment was enough.
        if self.prefs.dsIsFieldDebug:
            DrawDebug(self, drata)
        if self.tree: #Trees that don't exist no longer show signs of life; disabled due to topology issues and passing the hotkey through in addon trees (?).
            self.CallbackDrawTool(drata)
    def ToolGetNearestNodes(self, includePoorNodes=False):
        return GetNearestNodesFtg(self.tree.nodes[:], self.cursorLoc, self.uiScale, includePoorNodes)
    def ToolGetNearestSockets(self, nd):
        return GetNearestSocketsFtg(nd, self.cursorLoc, self.uiScale)
    def NextAssignmentRoot(self, flag):
        if self.tree:
            try:
                self.NextAssignmentTool(flag, self.prefs, self.tree)
            except:
                EdgePanData.isWorking = False #Currently only relevant for VLT. Consider making ~self.ErrorToolProc and letting VLT back off.
                bpy.types.SpaceNodeEditor.draw_handler_remove(self.handle, 'WINDOW')
                raise
    def ModalMouseNext(self, event, prefs):
        match event.type:
            case 'MOUSEMOVE':
                self.NextAssignmentRoot(False)
            case self.kmi.type|'ESC':
                if event.value=='RELEASE':
                    return True
        return False
    def modal(self, context, event):
        context.area.tag_redraw()
        if num:=(event.type=='WHEELUPMOUSE')-(event.type=='WHEELDOWNMOUSE'):
            self.ctView2d.cur.Zooming(self.cursorLoc, 1.0-num*0.15)
        self.ModalTool(event, self.prefs)
        if not self.ModalMouseNext(event, self.prefs):
            return {'RUNNING_MODAL'}
        #* Tool shutdown starts here *
        EdgePanData.isWorking = False
        if event.type=='ESC': #What the escape key is supposed to do.
            return {'CANCELLED'}
        with TryAndPass(): #It may already be deleted; see the second occurrence.
            bpy.types.SpaceNodeEditor.draw_handler_remove(self.handle, 'WINDOW')
        tree = self.tree
        if not tree:
            return {'FINISHED'}
        RestoreCollapsedNodes(tree.nodes)
        if (tree)and(tree.bl_idname=='NodeTreeUndefined'): #If an addon's node tree disappeared, its leftovers have NodeUndefined and NodeSocketUndefined.
            return {'CANCELLED'} #Links to SocketUndefined can't be created via the API anyway and there is little to do in such a tree, so exit.
        ##
        if not self.MatterPurposePoll():
            return {'CANCELLED'}
        if result:=self.MatterPurposeTool(event, self.prefs, tree):
            return result
        return {'FINISHED'}
    def invoke(self, context, event):
        tree = context.space_data.edit_tree
        self.tree = tree
        editorBlid = context.space_data.tree_type #Is `self.` really needed here?
        self.isInvokeInClassicTree = IsClassicTreeBlid(editorBlid)
        if not(self.usefulnessForCustomTree or self.isInvokeInClassicTree):
            return {'PASS_THROUGH'} #'CANCELLED'?.
        if (not self.usefulnessForUndefTree)and(editorBlid=='NodeTreeUndefined'):
            return {'CANCELLED'} #Exits without drawing.
        if not(self.usefulnessForNoneTree or tree):
            return {'FINISHED'}
        #Pass-through handling shared by all tools
        if (self.isPassThrough)and(tree)and('FINISHED' in bpy.ops.node.select('INVOKE_DEFAULT')): #The tree check comes second as a minor optimization.
            #If the tool hotkey matches the deselect hotkey, the node selected on the line above will be deselected again after the hand-off (but stay active).
            #So in such situations deselect it, to switch back to the selected one.
            tree.nodes.active.select = False #Done unconditionally for everything; otherwise selection would always happen without toggling, and detecting those situations is not worth the effort.
            return {'PASS_THROUGH'}
        ##
        self.kmi = GetOpKmi(self, event)
        if not self.kmi:
            return {'CANCELLED'} #If something went wrong overall, or the operator was invoked via a layout button.
        #If the keymap entry doesn't specify the operator's properties, they are read from the last call; so they must be reset to defaults.
        #Best done as early as possible; relevant for VQMT and VEST.
        for li in self.rna_type.properties:
            if li.identifier!='rna_type':
                #Note: whether a property is set in kmi is determined by `kmi.properties[li.identifier]` existing.
                setattr(self, li.identifier, getattr(self.kmi.properties, li.identifier)) #Found via reverse-engineering Blender with a debugger.
        ##
        self.prefs = Prefs() #Simple in the end.
        self.uiScale = context.preferences.system.dpi/72
        self.cursorLoc = context.space_data.cursor_location #This is a Vector copied by reference, so it can be bound once here.
        self.drata = VlDrawData(context, self.cursorLoc, self.uiScale, self.prefs)
        SolderThemeCols(context.preferences.themes[0].node_editor) #Same as fontId; though in most cases the theme won't change during the session.
        self.region = context.region
        self.ctView2d = View2D.GetFields(context.region.view2d)
        if self.prefs.vIsOverwriteZoomLimits:
            self.ctView2d.minzoom = self.prefs.vOwZoomMin
            self.ctView2d.maxzoom = self.prefs.vOwZoomMax
        ##
        if result:=self.InitToolPre(event): #Returning something is less relevant for 'Pre'.
            return result
        if result:=self.InitTool(event, self.prefs, tree): #Note: see topology; returning nothing is equivalent to returning `{'RUNNING_MODAL'}`.
            return result
        EdgePanInit(self, context.area)
        ##
        self.handle = bpy.types.SpaceNodeEditor.draw_handler_add(self.CallbackDrawRoot, (self.drata, context,), 'WINDOW', 'POST_PIXEL')
        if tree: #Note: see local topology; the tool itself could handle it, but each tool is explicitly disabled for missing trees.
            SolderSkLinks(self.tree)
            SaveCollapsedNodes(tree.nodes)
            self.NextAssignmentRoot(True) #NextAssignmentRoot must be called before modal_handler_add(). See https://projects.blender.org/blender/blender/issues/113479
        ##
        context.area.tag_redraw() #Needed to draw whatever was found on activation; the order here doesn't matter.
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

class VoronoiToolSk(VoronoiToolRoot): #1
    def CallbackDrawTool(self, drata):
        TemplateDrawSksToolHh(drata, self.fotagoSk)
    def MatterPurposePoll(self):
        return not not self.fotagoSk
    def InitToolPre(self, event):
        self.fotagoSk = None

class VoronoiToolPairSk(VoronoiToolSk): #2
    isCanBetweenFields: bpy.props.BoolProperty(name="Can between fields", default=True, description="Tool can connecting between different field types")
    def CallbackDrawTool(self, drata):
        TemplateDrawSksToolHh(drata, self.fotagoSk0, self.fotagoSk1)
    def SkBetweenFieldsCheck(self, sk1, sk2):
        #Note: given the purpose and name of this function, sk1 and sk2 must in any case come from the fields, and only from them.
        return (sk1.type in set_utilTypeSkFields)and( (self.isCanBetweenFields)and(sk2.type in set_utilTypeSkFields)or(sk1.type==sk2.type) )
    def InitToolPre(self, event):
        self.fotagoSk0 = None
        self.fotagoSk1 = None

class VoronoiToolTripleSk(VoronoiToolPairSk): #3
    def ModalTool(self, event, prefs):
        if (self.isStartWithModf)and(not self.canPickThird): #Who would seriously switch to picking a third socket by pressing and releasing a modifier?
            #That is very expensive; if a hotkey without modifiers was chosen, accept the reduced functionality. Or implement it yourself.
            self.canPickThird = not(event.shift or event.ctrl or event.alt)
    def InitToolPre(self, event):
        self.fotagoSk2 = None
        self.canPickThird = False
        self.isStartWithModf = (event.shift)or(event.ctrl)or(event.alt)

class VoronoiToolNd(VoronoiToolRoot): #1
    def CallbackDrawTool(self, drata):
        TemplateDrawNodeFull(drata, self.fotagoNd)
    def MatterPurposePoll(self):
        return not not self.fotagoNd
    def InitToolPre(self, event):
        self.fotagoNd = None

class VoronoiToolPairNd(VoronoiToolSk): #2
    def MatterPurposePoll(self):
        return self.fotagoNd0 and self.fotagoNd1
    def InitToolPre(self, event):
        self.fotagoNd0 = None
        self.fotagoNd1 = None

class VoronoiToolAny(VoronoiToolSk, VoronoiToolNd): #2
    @staticmethod
    def TemplateDrawAny(drata, ftg, *, cond):
        if cond:
            TemplateDrawNodeFull(drata, ftg)
        else:
            TemplateDrawSksToolHh(drata, ftg)
    def MatterPurposePoll(self):
        return self.fotagoAny
    def InitToolPre(self, event):
        self.fotagoAny = None

class EdgePanData:
    area = None #Should have been 'context', but it is always None.
    ctCur = None
    #Quick hack:
    isWorking = False
    view2d = None
    cursorPos = Vec2((0,0))
    uiScale = 1.0
    center = Vec2((0,0))
    delta = 0.0 #Deltas.
    zoomFac = 0.5
    speed = 1.0

def EdgePanTimer():
    delta = perf_counter()-EdgePanData.delta
    vec = EdgePanData.cursorPos*EdgePanData.uiScale
    field0 = Vec2(EdgePanData.view2d.view_to_region(vec.x, vec.y, clip=False))
    zoomWorld = (EdgePanData.view2d.view_to_region(vec.x+1000, vec.y, clip=False)[0]-field0.x)/1000
    #A bit more raymarching:
    field1 = field0-EdgePanData.center
    field2 = Vec2(( abs(field1.x), abs(field1.y) ))
    field2 = field2-EdgePanData.center+Vec2((10, 10)) #Slightly shrink the bounds for a cursor right at the screen edge.
    field2 = Vec2(( max(field2.x, 0), max(field2.y, 0) ))
    ##
    xi, yi, xa, ya = EdgePanData.ctCur.GetRaw()
    speedZoomSize = Vec2((xa-xi, ya-yi))/2.5*delta #125 without delta.
    field1 = field1.normalized()*speedZoomSize*((zoomWorld-1)/1.5+1)*EdgePanData.speed*EdgePanData.uiScale
    if (field2.x!=0)or(field2.y!=0):
        EdgePanData.ctCur.TranslateScaleFac((field1.x, field1.y), fac=EdgePanData.zoomFac)
    EdgePanData.delta = perf_counter() #"Sent into the unknown" before the next run.
    EdgePanData.area.tag_redraw()
    return 0.0 if EdgePanData.isWorking else None
def EdgePanInit(self, area):
    EdgePanData.area = area
    EdgePanData.ctCur = self.ctView2d.cur
    EdgePanData.isWorking = True
    EdgePanData.cursorPos = self.cursorLoc
    EdgePanData.uiScale = self.uiScale
    EdgePanData.view2d = self.region.view2d
    EdgePanData.center = Vec2((self.region.width/2, self.region.height/2))
    EdgePanData.delta = perf_counter() #...and there are also the "slight bounds".
    EdgePanData.zoomFac = 1.0-self.prefs.vEdgePanFac
    EdgePanData.speed = self.prefs.vEdgePanSpeed
    bpy.app.timers.register(EdgePanTimer, first_interval=0.0)

#I at the end of 2022: what a cute little addon, only 157 lines of code.
#I at the end of 2023: what on earth is going on here??

class StructBase(ctypes.Structure):
    _subclasses = []
    __annotations__ = {}
    def __init_subclass__(cls):
        cls._subclasses.append(cls)
    @staticmethod
    def _init_structs():
        functype = type(lambda: None)
        for cls in StructBase._subclasses:
            fields = []
            for field, value in cls.__annotations__.items():
                if isinstance(value, functype):
                    value = value()
                fields.append((field, value))
            if fields:
                cls._fields_ = fields
            cls.__annotations__.clear()
        StructBase._subclasses.clear()
    @classmethod
    def GetFields(cls, tar):
        return cls.from_address(tar.as_pointer())

#Layouts below follow the DNA/runtime headers of each Blender release (checked against 4.2 .. 5.4/main):
# https://projects.blender.org/blender/blender/src/branch/main/source/blender/makesdna/DNA_node_types.h
# https://projects.blender.org/blender/blender/src/branch/main/source/blender/blenkernel/BKE_node_runtime.hh
#Differences that matter for reading `bNodeSocket::runtime->location`:
# <4.2   : legacy layout (see the *Legacy classes).
# 4.2-5.0: `short stack_index`; `short_label` exists up to and including 5.0 (removed in 5.1).
# 5.0+   : `int stack_index`; bNodeSocketRuntime gains `inferred_structure_type` (int8).
# 5.2+   : bNodeSocketRuntime gains `UString identifier_ustr` (one pointer) before `changed_flag`.
#The runtime class inherits two empty bases (NonCopyable, NonMovable); MSVC doesn't apply the empty base optimization
# to multiple empty bases, so on Windows the data starts 8 bytes later (alignment of the first pointer).
class BNodeSocketRuntimeHandleLegacy(StructBase): #\source\blender\makesdna\DNA_node_types.h
    if isWin:
        _pad0:        ctypes.c_char*8
    declaration:  ctypes.c_void_p
    changed_flag: ctypes.c_uint32
    total_inputs: ctypes.c_short
    _pad1:        ctypes.c_char*2
    location:     ctypes.c_float*2
class BNodeSocketRuntimeHandle(StructBase): #bNodeSocketRuntime, Blender 4.2+
    if isWin:
        _pad0:                  ctypes.c_char*8
    declaration:                ctypes.c_void_p
    if bpy.app.version>=(5,2,0):
        identifier_ustr:        ctypes.c_void_p
    changed_flag:               ctypes.c_uint32
    total_inputs:               ctypes.c_short
    if bpy.app.version>=(5,0,0):
        inferred_structure_type: ctypes.c_int8
    location:                   ctypes.c_float*2 #Natural alignment (4) is applied by ctypes, same as C++.
class BNodeStack(StructBase):
    vec:        ctypes.c_float*4
    min:        ctypes.c_float
    max:        ctypes.c_float
    data:       ctypes.c_void_p
    hasinput:   ctypes.c_short
    hasoutput:  ctypes.c_short
    datatype:   ctypes.c_short
    sockettype: ctypes.c_short
    is_copy:    ctypes.c_short
    external:   ctypes.c_short
    _pad:       ctypes.c_char*4
class BNodeSocketLegacy(StructBase):
    next:                   ctypes.c_void_p #lambda: ctypes.POINTER(BNodeSocket)
    prev:                   ctypes.c_void_p #lambda: ctypes.POINTER(BNodeSocket)
    prop:                   ctypes.c_void_p
    identifier:             ctypes.c_char*64
    name:                   ctypes.c_char*64
    storage:                ctypes.c_void_p
    in_out:                 ctypes.c_short
    typeinfo:               ctypes.c_void_p
    idname:                 ctypes.c_char*64
    default_value:          ctypes.c_void_p
    _pad:                   ctypes.c_char*4
    label:                  ctypes.c_char*64
    description:            ctypes.c_char*64
    if (viaverIsBlender4)and(bpy.app.version_string!='4.0.0 Alpha'):
        short_label:            ctypes.c_char*64
    default_attribute_name: ctypes.POINTER(ctypes.c_char)
    to_index:               ctypes.c_int
    link:                   ctypes.c_void_p
    ns:                     BNodeStack
    runtime:                ctypes.POINTER(BNodeSocketRuntimeHandleLegacy)

class BNodeSocket(StructBase): #Blender 4.2+
    next:                   ctypes.c_void_p
    prev:                   ctypes.c_void_p
    prop:                   ctypes.c_void_p
    identifier:             ctypes.c_char*64
    name:                   ctypes.c_char*64
    storage:                ctypes.c_void_p
    type:                   ctypes.c_short
    flag:                   ctypes.c_short
    limit:                  ctypes.c_short
    in_out:                 ctypes.c_short
    typeinfo:               ctypes.c_void_p
    idname:                 ctypes.c_char*64
    default_value:          ctypes.c_void_p
    if bpy.app.version>=(5,0,0):
        stack_index:        ctypes.c_int
        display_shape:      ctypes.c_char
        attribute_domain:   ctypes.c_char
        _pad:               ctypes.c_char*2
    else:
        stack_index:        ctypes.c_short
        display_shape:      ctypes.c_char
        attribute_domain:   ctypes.c_char
        _pad:               ctypes.c_char*4
    label:                  ctypes.c_char*64
    if bpy.app.version<(5,1,0):
        short_label:        ctypes.c_char*64
    description:            ctypes.c_char*64
    default_attribute_name: ctypes.c_void_p
    own_index:              ctypes.c_int
    to_index:               ctypes.c_int
    link:                   ctypes.c_void_p
    ns:                     BNodeStack
    runtime:                ctypes.POINTER(BNodeSocketRuntimeHandle)

class BNodeType(StructBase): #\source\blender\blenkernel\BKE_node.h
    idname:         ctypes.c_char*64
    type:           ctypes.c_int
    ui_name:        ctypes.c_char*64
    ui_description: ctypes.c_char*256
    ui_icon:        ctypes.c_int
    if bpy.app.version>=(4,0,0):
        char:           ctypes.c_void_p
    width:          ctypes.c_float
    minwidth:       ctypes.c_float
    maxwidth:       ctypes.c_float
    height:         ctypes.c_float
    minheight:      ctypes.c_float
    maxheight:      ctypes.c_float
    nclass:         ctypes.c_int16 #https://github.com/ugorek000/ManagersNodeTree
class BNode(StructBase): #For VRT.
    next:    lambda: ctypes.POINTER(BNode)
    prev:    lambda: ctypes.POINTER(BNode)
    inputs:     ctypes.c_void_p*2
    outputs:    ctypes.c_void_p*2
    name:       ctypes.c_char*64
    identifier: ctypes.c_int
    flag:       ctypes.c_int
    idname:     ctypes.c_char*64
    typeinfo:   ctypes.POINTER(BNodeType)
    type:       ctypes.c_int16
    ui_order:   ctypes.c_int16
    custom1:    ctypes.c_int16
    custom2:    ctypes.c_int16
    custom3:    ctypes.c_float
    custom4:    ctypes.c_float
    id:         ctypes.c_void_p
    storage:    ctypes.c_void_p
    prop:       ctypes.c_void_p
    parent:     ctypes.c_void_p
    locx:       ctypes.c_float
    locy:       ctypes.c_float
    width:      ctypes.c_float
    height:     ctypes.c_float
    offsetx:    ctypes.c_float
    offsety:    ctypes.c_float
    label:      ctypes.c_char*64
    color:      ctypes.c_float*3
#Thanks to the user "Oxicid" for this piece of ctypes code.
#The developers gave no API for socket positions, so it had to be added manually (forced by 'Blender 4.0 alpha').
#Done in pure Python; see https://projects.blender.org/blender/blender/pulls/117809.
#NOTE: the struct layout is version-specific; SkGetLocVec() below falls back safely when it doesn't match.

#ctypes layouts are known-good only for these versions; newer ones need the headers re-checked (see comments above).
isCtypesLayoutSafe = bpy.app.version<(5,5,0)
isCtypesNodeTypeSafe = bpy.app.version<(4,4,0) #`bNodeType` (used for node colors) changed a lot in 4.4+; not mapped.
BNodeSocketAny = BNodeSocket if bpy.app.version>=(4,2,0) else BNodeSocketLegacy

def IsReadable(address, size=16):
    """True if `size` bytes at `address` can be read without crashing. Protects against a wrong struct layout."""
    if (not address)or(address<0x10000):
        return False
    try:
        if isWin:
            return not ctypes.windll.kernel32.IsBadReadPtr(ctypes.c_void_p(address), ctypes.c_size_t(size))
        import os
        rfd, wfd = os.pipe()
        try:
            libc = ctypes.CDLL(None, use_errno=True)
            libc.write.argtypes = (ctypes.c_int, ctypes.c_void_p, ctypes.c_size_t)
            libc.write.restype = ctypes.c_ssize_t
            return libc.write(wfd, ctypes.c_void_p(address), size)==size #EFAULT instead of a crash for bad memory.
        finally:
            os.close(rfd); os.close(wfd)
    except Exception:
        return False

def GetNodeClassSafe(nd):
    """Node class id via ctypes; returns None when the layout isn't known to match."""
    if not isCtypesNodeTypeSafe:
        return None
    try:
        ti = BNode.GetFields(nd).typeinfo
        return ti.contents.nclass if ti else None
    except (ValueError, OSError):
        return None

def SkGetLocVec(sk):
    """Return the socket position in scaled region space (same units the old runtime.location used).
    Reads `bNodeSocket::runtime->location` through ctypes; falls back to an estimate if anything looks wrong.
    Blender has no Python API for this (the proposal was rejected, see projects.blender.org PR #117809)."""
    if (not sk.enabled)or(sk.hide):
        return Vec2((0, 0))
    if isCtypesLayoutSafe:
        try:
            ptrRuntime = ctypes.cast(BNodeSocketAny.GetFields(sk).runtime, ctypes.c_void_p).value
            if IsReadable(ptrRuntime, ctypes.sizeof(BNodeSocketRuntimeHandle)):
                x, y = BNodeSocketAny.GetFields(sk).runtime.contents.location[:]
                if (abs(x)<1e6)and(abs(y)<1e6)and(x==x)and(y==y): #Reject NaN / garbage.
                    return Vec2((x, y))
        except (ValueError, OSError, AttributeError):
            pass
    return SkEstimateLocVec(sk)

def SkEstimateLocVec(sk):
    nd = sk.node
    uiScale = bpy.context.preferences.system.dpi/72
    loc = RecrGetNodeFinalLoc(nd)
    if nd.type=='REROUTE':
        return Vec2(loc)*uiScale
    dim = Vec2(nd.dimensions) #Already includes the UI scale.
    isOut = sk.is_output
    sks = [s for s in (nd.outputs if isOut else nd.inputs) if (s.enabled)and(not s.hide)]
    idx = sks.index(sk) if sk in sks else 0
    #Outputs are stacked from the top of the node, inputs from the bottom; fixed row height is a rough estimate.
    rowHei = 22*uiScale
    if isOut:
        y = loc.y*uiScale-(40*uiScale)-idx*rowHei
    else:
        y = loc.y*uiScale-dim.y+(len(sks)-1-idx)*rowHei+rowHei
    x = loc.x*uiScale+(dim.x if isOut else 0)
    return Vec2((x, y))

class RectBase(StructBase):
    def GetRaw(self):
        return self.xmin, self.ymin, self.xmax, self.ymax
    def TranslateRaw(self, xy):
        self.xmin += xy[0]
        self.xmax += xy[0]
        self.ymin += xy[1]
        self.ymax += xy[1]
    def TranslateScaleFac(self, xy, fac=0.5):
        if xy[0]>0:
            self.xmin += xy[0]*fac
            self.xmax += xy[0]
        elif xy[0]<0:
            self.xmin += xy[0]
            self.xmax += xy[0]*fac
        ##
        if xy[1]>0:
            self.ymin += xy[1]*fac
            self.ymax += xy[1]
        elif xy[1]<0:
            self.ymin += xy[1]
            self.ymax += xy[1]*fac
    def Zooming(self, center=None, fac=1.0):
        if center:
            centerX = center[0]
            centerY = center[1]
        else:
            centerX = (self.xmax+self.xmin)/2
            centerY = (self.ymax+self.ymin)/2
        self.xmax = (self.xmax-centerX)*fac+centerX
        self.xmin = (self.xmin-centerX)*fac+centerX
        self.ymax = (self.ymax-centerY)*fac+centerY
        self.ymin = (self.ymin-centerY)*fac+centerY
class Rctf(RectBase):
    xmin: ctypes.c_float
    xmax: ctypes.c_float
    ymin: ctypes.c_float
    ymax: ctypes.c_float
class Rcti(RectBase):
    xmin: ctypes.c_int
    xmax: ctypes.c_int
    ymin: ctypes.c_int
    ymax: ctypes.c_int
class View2D(StructBase): #\source\blender\makesdna\DNA_view2d_types.h
    tot:       Rctf
    cur:       Rctf
    vert:      Rcti
    hor:       Rcti
    mask:      Rcti
    min:       ctypes.c_float*2
    max:       ctypes.c_float*2
    minzoom:   ctypes.c_float
    maxzoom:   ctypes.c_float
    scroll:    ctypes.c_short
    scroll_ui: ctypes.c_short
    keeptot:   ctypes.c_short
    keepzoom:  ctypes.c_short
    def GetZoom(self):
        return (self.mask.xmax-self.mask.xmin)/(self.cur.xmax-self.cur.xmin) #Thanks to keepzoom==3, only one axis needs to be read.

StructBase._init_structs()

viaverSkfMethod = -1 #Switch/soldering for the successful interaction method. Could be distributed over a version map, but trying "in practice" is more elegant.

#Note: ViaVers have not been updated.
def ViaVerNewSkf(tree, isSide, ess, name):
    if viaverIsBlender4: #Todo1VV: rethink the topology; global functions with methods and a global variable pointing to the successful one, with "full latching".
        global viaverSkfMethod
        if viaverSkfMethod==-1:
            viaverSkfMethod = 1+hasattr(tree.interface,'items_tree')
        socketType = ess if type(ess)==str else SkConvertTypeToBlid(ess)
        match viaverSkfMethod:
            case 1: skf = tree.interface.new_socket(name, in_out={'OUTPUT' if isSide else 'INPUT'}, socket_type=socketType)
            case 2: skf = tree.interface.new_socket(name, in_out='OUTPUT' if isSide else 'INPUT', socket_type=socketType)
    else:
        skf = (tree.outputs if isSide else tree.inputs).new(ess if type(ess)==str else ess.bl_idname, name)
    return skf
def ViaVerGetSkfa(tree, isSide):
    if viaverIsBlender4:
        global viaverSkfMethod
        if viaverSkfMethod==-1:
            viaverSkfMethod = 1+hasattr(tree.interface,'items_tree')
        match viaverSkfMethod:
            case 1: return tree.interface.ui_items
            case 2: return tree.interface.items_tree
    else:
        return (tree.outputs if isSide else tree.inputs)
def ViaVerGetSkf(tree, isSide, name):
    return ViaVerGetSkfa(tree, isSide).get(name)
def ViaVerSkfRemove(tree, isSide, name):
    if viaverIsBlender4:
        tree.interface.remove(name)
    else:
        (tree.outputs if isSide else tree.inputs).remove(name)

class Equestrian():
    set_equestrianNodeTypes = {'GROUP', 'GROUP_INPUT', 'GROUP_OUTPUT', 'SIMULATION_INPUT', 'SIMULATION_OUTPUT', 'REPEAT_INPUT', 'REPEAT_OUTPUT'}
    is_simrep = property(lambda a: a.type in {'SIM','REP'})
    @staticmethod
    def IsSocketDefinitely(ess):
        base = ess.bl_rna
        while base:
            dnf = base.identifier
            base = base.base
        if dnf=='NodeSocket':
            return True
        if dnf=='Node':
            return False
        return None
    @staticmethod
    def IsSimRepCorrectSk(node, skTar):
        if (skTar.bl_idname=='NodeSocketVirtual')and(node.type in {'SIMULATION_INPUT', 'SIMULATION_OUTPUT', 'REPEAT_INPUT', 'REPEAT_OUTPUT'}):
            return False
        match node.type:
            case 'SIMULATION_INPUT':
                return skTar!=node.outputs[0]
            case 'SIMULATION_OUTPUT'|'REPEAT_INPUT':
                return skTar!=node.inputs[0]
            case _:
                return True #raise Exception("IsSimRepCorrectSk() was called not for SimRep")
    def IsContainsSkf(self, skfTar):
        for skf in self.skfa: #There is no API for this (or I didn't find one), so the match is checked "in practice".
            if skf==skfTar:
                return True
        return False
    def GetSkfFromSk(self, skTar):
        if skTar.node!=self.node:
            raise Exception(f"Equestrian node is not equal `{skTar.path_from_id()}`")
        match self.type:
            case 'SIM'|'REP':
                match self.type: #Check whether the socket is built-in for a SimRep.
                    case 'SIM':
                        if self.node.type=='SIMULATION_INPUT':
                            if skTar==self.node.outputs[0]:
                                raise Exception("Socket \"Delta Time\" does not have interface.")
                        else:
                            if skTar==self.node.inputs[0]:
                                raise Exception("Socket \"Skip\" does not have interface.")
                    case 'REP':
                        if self.node.type=='REPEAT_INPUT':
                            if skTar==self.node.inputs[0]:
                                raise Exception("Socket \"Iterations\" does not have interface.")
                for skf in self.skfa:
                    if skf.name==skTar.name:
                        return skf
                raise Exception(f"Interface not found from `{skTar.path_from_id()}`") #If the socket was renamed directly on the node and not through the interfaces.
            case 'CLASSIC'|'GROUP':
                for skf in self.skfa:
                    if (skf.item_type=='SOCKET')and(skf.identifier==skTar.identifier):
                        return skf
    def GetSkFromSkf(self, skfTar, *, isOut):
        if not self.IsContainsSkf(skfTar):
            raise Exception(f"Equestrian items does not contain `{skfTar}`")
        match self.type:
            case 'SIM'|'REP':
                for sk in (self.node.outputs if isOut else self.node.inputs):
                    if sk.name==skfTar.name:
                        return sk
                raise Exception(f"Not found socket for `{skfTar}`")
            case 'CLASSIC'|'GROUP':
                if skfTar.item_type=='PANEL':
                    raise Exception(f"`Panel cannot be used for search: {skfTar}`")
                for sk in (self.node.outputs if isOut else self.node.inputs):
                    if sk.identifier==skfTar.identifier:
                        return sk
                raise Exception(f"`Socket for node side not found: {skfTar}`")
    def NewSkfFromSk(self, skTar, isFlipSide=False):
        newName = GetSkLabelName(skTar)
        match self.type:
            case 'SIM':
                if skTar.type not in {'VALUE','INT','BOOLEAN','VECTOR','ROTATION','STRING','RGBA','GEOMETRY'}: #todo1v6: it would be good to reverse-engineer where these are instead of hardcoding.
                    raise Exception(f"Socket type is not supported by Simulation: `{skTar.path_from_id()}`")
                return self.skfa.new(skTar.type, newName)
            case 'REP':
                if skTar.type not in {'VALUE','INT','BOOLEAN','VECTOR','ROTATION','STRING','RGBA','OBJECT','IMAGE','GEOMETRY','COLLECTION','MATERIAL'}:
                    raise Exception(f"Socket type is not supported by Repeating: `{skTar.path_from_id()}`")
                return self.skfa.new(skTar.type, newName)
            case 'CLASSIC'|'GROUP':
                skfNew = self.skfa.data.new_socket(newName, socket_type=SkConvertTypeToBlid(skTar), in_out='OUTPUT' if (skTar.is_output^isFlipSide) else 'INPUT')
                skfNew.hide_value = skTar.hide_value
                if hasattr(skfNew,'default_value'):
                    skfNew.default_value = skTar.default_value
                    if hasattr(skfNew,'min_value'):
                        nd = skTar.node
                        if (nd.type in {'GROUP_INPUT', 'GROUP_OUTPUT'})or( (nd.type=='GROUP')and(nd.node_tree) ): #If the socket is from another node group, make a full copy.
                            skf = Equestrian(nd).GetSkfFromSk(skTar)
                            for pr in skfNew.rna_type.properties:
                                if not(pr.is_readonly or pr.is_registered):
                                    setattr(skfNew, pr.identifier, getattr(skf, pr.identifier))
                    #tovo2v6: Blender socket id substitution map for `skfNew.subtype =`.
                    #Todo0: find a way to hook in before creation so all groups get the socket with the sfk default value immediately. How does Blender do it?
                    def FixInTree(tree):
                        for nd in tree.nodes:
                            if (nd.type=='GROUP')and(nd.node_tree==self.tree):
                                for sk in nd.inputs:
                                    if sk.identifier==skfNew.identifier:
                                        sk.default_value = skTar.default_value
                    for ng in bpy.data.node_groups:
                        if IsClassicTreeBlid(ng.bl_idname):
                            FixInTree(ng)
                    for att in ('materials','scenes','worlds','textures','lights','linestyles'): #Is this all of them, or did I forget one?
                        for dt in getattr(bpy.data, att):
                            if dt.node_tree: #For materials -- https://github.com/ugorek000/VoronoiLinker/issues/19; unclear how it can be None.
                                FixInTree(dt.node_tree)
                return skfNew
    def MoveBySkfs(self, skfFrom, skfTo, *, isSwap=False): #Could also take on the "BySks" hassle, but that is the caller's concern.
        match self.type:
            case 'SIM'|'REP':
                inxFrom = -1
                inxTo = -1
                #See the skf presence check in GetSkFromSkf().
                for cyc, skf in enumerate(self.skfa):
                    if skf==skfFrom:
                        inxFrom = cyc
                    if skf==skfTo:
                        inxTo = cyc
                if inxFrom==-1:
                    raise Exception(f"Index not found from `{skfFrom}`")
                if inxTo==-1:
                    raise Exception(f"Index not found from `{skfTo}`")
                self.skfa.move(inxFrom, inxTo)
                if isSwap:
                    self.skfa.move(inxTo+(1-(inxTo>inxFrom)*2), inxFrom)
            case 'CLASSIC'|'GROUP':
                if not self.IsContainsSkf(skfFrom):
                    raise Exception(f"Equestrian tree is not equal for `{skfFrom}`")
                if not self.IsContainsSkf(skfTo):
                    raise Exception(f"Equestrian tree is not equal for `{skfTo}`")
                #I don't know a proper way to implement this without reconnecting to/from panels; this is probably the only way.
                list_panels = [ [None, None, None, None, ()] ]
                skfa = self.skfa
                #Remember panels:
                scos = {False:0, True:0}
                for skf in skfa:
                    if skf.item_type=='PANEL':
                        list_panels[-1][4] = (scos[False], scos[True])
                        list_panels.append( [None, skf.name, skf.description, skf.default_closed, (0, 0)] )
                        scos = {False:0, True:0}
                    else:
                        scos[skf.in_out=='OUTPUT'] += 1
                list_panels[-1][4] = (scos[False], scos[True])
                #Delete panels:
                skft = skfa.data
                tgl = True
                while tgl:
                    tgl = False
                    for skf in skfa:
                        if skf.item_type=='PANEL':
                            skft.remove(skf)
                            tgl = True
                            break
                #Do the move:
                inxFrom = skfFrom.index
                inxTo = skfTo.index
                isDir = inxTo>inxFrom
                skft.move(skfa[inxFrom], inxTo+isDir)
                if isSwap:
                    skft.move(skfa[inxTo+(1-isDir*2)], inxFrom+(not isDir))
                #Restore panels:
                for li in list_panels[1:]:
                    li[0] = skft.new_panel(li[1], description=li[2], default_closed=li[3])
                scoSkf = 0
                scoPanel = length(list_panels)-1
                tgl = False
                for skf in reversed(skfa): #Go from the end, otherwise moved items in panels would be iterated more than once.
                    if skf.item_type=='SOCKET':
                        if (skf.in_out=='OUTPUT')and(not tgl):
                            tgl = True
                            scoSkf = 0
                            scoPanel = length(list_panels)-1
                        if scoSkf==list_panels[scoPanel][4][tgl]:
                            scoPanel -= 1
                            while (scoPanel>0)and(not list_panels[scoPanel][4][tgl]): #A panel may contain zero sockets of its side.
                                scoPanel -= 1
                            scoSkf = 0
                        if scoPanel>0:
                            skft.move_to_parent(skf, list_panels[scoPanel][0], 0) #Because of 'reversed(skfa)' the position problem vanishes and it is just '0'.
                        scoSkf += 1
    def __init__(self, snkd): #"snkd" = sk or nd.
        isSk = hasattr(snkd,'link_limit') #self.IsSocketDefinitely(snkd)
        ndEq = snkd.node if isSk else snkd
        if ndEq.type not in self.set_equestrianNodeTypes:
            raise Exception(f"Equestrian not found from `{snkd.path_from_id()}`")
        self.tree = snkd.id_data
        self.node = ndEq
        ndEq = getattr(ndEq,'paired_output', ndEq)
        match ndEq.type:
            case 'GROUP_OUTPUT'|'GROUP_INPUT':
                self.type = 'CLASSIC'
                self.skfa = ndEq.id_data.interface.items_tree
            case 'SIMULATION_OUTPUT':
                self.type = 'SIM'
                self.skfa = ndEq.state_items
            case 'REPEAT_OUTPUT':
                self.type = 'REP'
                self.skfa = ndEq.repeat_items
            case 'GROUP':
                self.type = 'GROUP'
                if not ndEq.node_tree:
                    raise Exception(f"Tree for nodegroup `{ndEq.path_from_id()}` not found, from `{snkd.path_from_id()}`")
                self.skfa = ndEq.node_tree.interface.items_tree

#dict_solderedSkLinksRaw = {}
#def SkGetSolderedLinksRaw(self): #.vl_sold_links_raw
#    return dict_solderedSkLinksRaw.get(self, [])

dict_solderedSkLinksFinal = {}
def SkGetSolderedLinksFinal(self): #.vl_sold_links_final
    return dict_solderedSkLinksFinal.get(self, [])

dict_solderedSkIsFinalLinkedCount = {}
def SkGetSolderedIsFinalLinkedCount(self): #.vl_sold_is_final_linked_cou
    return dict_solderedSkIsFinalLinkedCount.get(self, 0)

def SolderSkLinks(tree):
    def Update(dict_data, lk):
        dict_data.setdefault(lk.from_socket, []).append(lk)
        dict_data.setdefault(lk.to_socket, []).append(lk)
    #dict_solderedSkLinksRaw.clear()
    dict_solderedSkLinksFinal.clear()
    dict_solderedSkIsFinalLinkedCount.clear()
    for lk in tree.links:
        #Update(dict_solderedSkLinksRaw, lk)
        if (lk.is_valid)and not(lk.is_muted or lk.is_hidden):
            Update(dict_solderedSkLinksFinal, lk)
            dict_solderedSkIsFinalLinkedCount.setdefault(lk.from_socket, 0)
            dict_solderedSkIsFinalLinkedCount[lk.from_socket] += 1
            dict_solderedSkIsFinalLinkedCount.setdefault(lk.to_socket, 0)
            dict_solderedSkIsFinalLinkedCount[lk.to_socket] += 1

def RegisterSolderings():
    txtDoc = "Property from and only for VoronoiLinker addon."
    #bpy.types.NodeSocket.vl_sold_links_raw = property(SkGetSolderedLinksRaw)
    bpy.types.NodeSocket.vl_sold_links_final = property(SkGetSolderedLinksFinal)
    bpy.types.NodeSocket.vl_sold_is_final_linked_cou = property(SkGetSolderedIsFinalLinkedCount)
    #bpy.types.NodeSocket.vl_sold_links_raw.__doc__ = txtDoc
    bpy.types.NodeSocket.vl_sold_links_final.__doc__ = txtDoc
    bpy.types.NodeSocket.vl_sold_is_final_linked_cou.__doc__ = txtDoc
def UnregisterSolderings():
    #del bpy.types.NodeSocket.vl_sold_links_raw
    del bpy.types.NodeSocket.vl_sold_links_final
    del bpy.types.NodeSocket.vl_sold_is_final_linked_cou

#Adds support for collapsed nodes:
#Not "honest" support: rounded corners and the corresponding drawing changes are not handled.
#Until an API for socket positions exists, this is the best available.
dict_collapsedNodes = {}
def SaveCollapsedNodes(nodes):
    dict_collapsedNodes.clear()
    for nd in nodes:
        dict_collapsedNodes[nd] = nd.hide
#Only the nearest node is not shown expanded; instead a "trail" is left.
#This avoids chaotic flickering and lets you pass over, expand, calm down, see the current situation, and connect what you need.
def RestoreCollapsedNodes(nodes):
    for nd in nodes:
        if dict_collapsedNodes.get(nd, None): #Tools may create nodes in the process; for example vptRvEeIsSavePreviewResults.
            nd.hide = dict_collapsedNodes[nd]

class Fotago(): #Found Target Goal; "the rest is up to you".
    #def __getattr__(self, att): #Careful, it is about 5 times slower.
    #    return getattr(self.target, att) #Careful, it is about 5 times slower.
    def __init__(self, target, *, dist=0.0, pos=Vec2((0.0, 0.0)), dir=0, boxHeiBound=(0.0, 0.0), text=""):
        #self.target = target
        self.tar = target
        #self.sk = target #Fotago.sk = property(lambda a:a.target)
        #self.nd = target #Fotago.nd = property(lambda a:a.target)
        self.blid = target.bl_idname #Fotago.blid = property(lambda a:a.target.bl_idname)
        self.dist = dist
        self.pos = pos
        #Only needed for sockets below.
        self.dir = dir
        self.boxHeiBound = boxHeiBound
        self.soldText = text #Needed for translation support. Fetching the translation on every draw is too costly, so it is cached here.

def GenFtgFromNd(nd, pos, uiScale): #Extracted from GetNearestNodesFtg; VLTT required it.
    def DistanceField(field0, boxbou): #Thanks to RayMarching, which inspired this.
        field1 = Vec2(( (field0.x>0)*2-1, (field0.y>0)*2-1 ))
        field0 = Vec2(( abs(field0.x), abs(field0.y) ))-boxbou/2
        field2 = Vec2(( max(field0.x, 0.0), max(field0.y, 0.0) ))
        field3 = Vec2(( abs(field0.x), abs(field0.y) ))
        field3 = field3*Vec2((field3.x<=field3.y, field3.x>field3.y))
        field3 = field3*-( (field2.x+field2.y)==0.0 )
        return (field2+field3)*field1
    isReroute = nd.type=='REROUTE'
    #The technical size of a reroute is explicitly overwritten to be 4 times smaller than it is.
    #Unlike other nodes, a reroute does not change size with uiScale, so it must not be divided by 'uiScale'.
    ndSize = Vec2((4, 4)) if isReroute else nd.dimensions/uiScale
    #For a node, the position is its center. For a reroute, the position is already its visual center.
    ndCenter = RecrGetNodeFinalLoc(nd).copy() if isReroute else RecrGetNodeFinalLoc(nd)+ndSize/2*Vec2((1.0, -1.0))
    if nd.hide: #For VHT: a quick workaround with the available means.
        ndCenter.y += ndSize.y/2-10 #Be careful with this write; it may be a direct pointer if the node above is a reroute (https://github.com/ugorek000/VoronoiLinker/issues/16).
    #Construct the distance field
    vec = DistanceField(pos-ndCenter, ndSize)
    #Add the processed node to the list
    return Fotago(nd, dist=vec.length, pos=pos-vec)
def GetNearestNodesFtg(nodes, samplePos, uiScale, includePoorNodes=True): #Returns a list of the nearest nodes. A true distance field.
    #Almost true: rounded corners are not computed. Their absence doesn't matter and computing them needs more work.
    #Rounded corners matter for collapsed nodes, but those are not worth the effort.
    ##
    #Frames are skipped, since no tool needs them.
    #Nodes without sockets are like frames, so they can be ignored at the search stage.
    return sorted([GenFtgFromNd(nd, samplePos, uiScale) for nd in nodes if (nd.type!='FRAME')and( (nd.inputs)or(nd.outputs)or(includePoorNodes) )], key=lambda a:a.dist)

#A custom acceleration structure was considered, but information about the "second nearest" is needed too, so full processing seems unavoidable.
#If you know how to speed this up while keeping that information, let me know.
#Performance has never been a problem, so this is purely for aesthetics.
#Collapsed nodes, which may expand in the process, also complicate caching.

def GenFtgsFromPuts(nd, isSide, samplePos, uiScale): #Extracted for vptRvEeSksHighlighting.
    #Note: this function must get the side from the flag itself, because of `reversed(nd.inputs)`.
    def SkIsLinkedVisible(sk):
        if not sk.is_linked:
            return True
        return (sk.vl_sold_is_final_linked_cou)and(sk.vl_sold_links_final[0].is_muted)
    list_result = []
    ndDim = Vec2(nd.dimensions/uiScale) #"nd.dimensions" already includes the UI scale correction, so convert them back to world units.
    for sk in nd.outputs if isSide else reversed(nd.inputs):
        #Ignore disabled and hidden sockets
        if (sk.enabled)and(not sk.hide):
            pos = SkGetLocVec(sk)/uiScale #Socket position (with fallbacks, see SkGetLocVec).
            #There is no API for the socket layout height either, so this is hacked in point by point for now.
            hei = 0
            if (not isSide)and(sk.type=='VECTOR')and(SkIsLinkedVisible(sk))and(not sk.hide_value):
                if "VectorDirection" in str(sk.rna_type):
                    hei = 2
                elif not( (nd.type in ('BSDF_PRINCIPLED','SUBSURFACE_SCATTERING'))and(not viaverIsBlender4) )or( not(sk.name in ("Subsurface Radius","Radius"))):
                    hei = 3 #todo1v6 ctypes, flag==1024
            boxHeiBound = (pos.y-11-hei*20,  pos.y+11+max(sk.vl_sold_is_final_linked_cou-2,0)*5*(not isSide))
            txt = TranslateIface(GetSkLabelName(sk)) if sk.bl_idname!='NodeSocketVirtual' else TranslateIface("Virtual" if not sk.name else GetSkLabelName(sk))
            list_result.append(Fotago(sk, dist=(samplePos-pos).length, pos=pos, dir= 1 if sk.is_output else -1 , boxHeiBound=boxHeiBound, text=txt))
    return list_result
def GetNearestSocketsFtg(nd, samplePos, uiScale): #Returns the list of "nearest sockets": an honest distance field with Voronoi cells. The addon is named after exactly this.
    #A reroute is trivial: one input and one output, and the socket positions are the node itself.
    if nd.type=='REROUTE':
        loc = RecrGetNodeFinalLoc(nd)
        L = lambda a: Fotago(a, dist=(samplePos-loc).length, pos=loc, dir=1 if a.is_output else -1, boxHeiBound=(-1, -1), text=nd.label if nd.label else TranslateIface(a.name))
        return [L(nd.inputs[0])], [L(nd.outputs[0])]
    list_ftgSksIn = GenFtgsFromPuts(nd, False, samplePos, uiScale)
    list_ftgSksOut = GenFtgsFromPuts(nd, True, samplePos, uiScale)
    list_ftgSksIn.sort(key=lambda a:a.dist)
    list_ftgSksOut.sort(key=lambda a:a.dist)
    return list_ftgSksIn, list_ftgSksOut

#The whole addon started life for this tool alone, hence the matching names.
#Then it grew into the mainstream trio, and now there are more than 7 tools.
#Duplicate comments exist only here (and generally decrease further down). In disputed situations use VLT as the reference.
class VoronoiLinkerTool(VoronoiToolPairSk): #The holy of holies; the very first tool and the boss of all tools. Glory to the distance field!
    bl_idname = 'node.voronoi_linker'
    bl_label = "Voronoi Linker"
    usefulnessForCustomTree = True
    usefulnessForUndefTree = True
    def CallbackDrawTool(self, drata):
        TemplateDrawSksToolHh(drata, self.fotagoSkOut, self.fotagoSkIn, sideMarkHh=-1, isClassicFlow=True)
    @staticmethod
    def SkPriorityIgnoreCheck(sk): #False -- ignore.
        #This function was added on external request (as was VLNST).
        set_ndBlidsWithAlphaSk = {'ShaderNodeTexImage', 'GeometryNodeImageTexture', 'CompositorNodeImage', 'ShaderNodeValToRGB', 'CompositorNodeValToRGB'}
        if sk.node.bl_idname in set_ndBlidsWithAlphaSk:
            return sk.name!="Alpha" #sk!=sk.node.outputs[1]
        return True
    def NextAssignmentTool(self, isFirstActivation, prefs, tree): #Todo0NA: ToolAssignmentFirst, Next, /^Root/; several NA(), node-socket for the first, node-socket for the second.
        #If no suitable socket is found, the previous choice stays, so the cursor can't be moved back to "cancel" the pick, which is inconvenient.
        self.fotagoSkIn = None #Hence it is reset every time before searching.
        for ftgNd in self.ToolGetNearestNodes():
            nd = ftgNd.tar
            list_ftgSksIn, list_ftgSksOut = self.ToolGetNearestSockets(nd)
            if isFirstActivation:
                for ftg in list_ftgSksOut:
                    if (self.isFirstCling)or(ftg.blid!='NodeSocketVirtual')and( (not prefs.vltPriorityIgnoring)or(self.SkPriorityIgnoreCheck(ftg.tar)) ):
                        self.fotagoSkOut = ftg
                        break
            self.isFirstCling = True
            #Get the input by conditions:
            skOut = FtgGetTargetOrNone(self.fotagoSkOut)
            if skOut: #The first pass is always isFirstActivation==True, but the node may have no outputs.
                #Note: the node of the activation socket (isFirstActivation==True) must always be uncollapsed.
                #Collapse works for reroutes even if not visible; no handling is needed now that collapse support exists.
                CheckUncollapseNodeAndReNext(nd, self, cond=isFirstActivation, flag=True)
                #At this stage negating conditions simply find another result: "if not this one, then another".
                for ftg in list_ftgSksIn:
                    #Note: the `|=` operator still forces evaluation of the right operand.
                    skIn = ftg.tar
                    #For an allowed group, allow transitions. A reroute can connect to any socket on both sides regardless of types.
                    tgl = self.SkBetweenFieldsCheck(skIn, skOut)or( (skOut.node.type=='REROUTE')or(skIn.node.type=='REROUTE') )and(prefs.vltReroutesCanInAnyType)
                    #Interface handling moved to VIT; now only between virtual sockets.
                    tgl = (tgl)or( (skIn.bl_idname=='NodeSocketVirtual')and(skOut.bl_idname=='NodeSocketVirtual') )
                    #If the type names match
                    tgl = (tgl)or(skIn.bl_idname==skOut.bl_idname) #Note: including addon sockets.
                    #If addon sockets are in classic trees: allowed to connect to all classic ones, and classic ones to all addon ones.
                    tgl = (tgl)or(self.isInvokeInClassicTree)and(IsClassicSk(skOut)^IsClassicSk(skIn))
                    #Note: SkBetweenFieldsCheck() only checks between fields, hence the explicit check that `bl_idname` matches.
                    if tgl:
                        self.fotagoSkIn = ftg
                        break #Only the first nearest satisfying the conditions should be processed; otherwise the result would be the farthest.
                #At this stage negating conditions yield no result, i.e. "nothing found", which is handled by the corresponding drawing.
                if self.fotagoSkIn:
                    if self.fotagoSkOut.tar.node==self.fotagoSkIn.tar.node: #If the nearest input for the output belongs to its own node
                        self.fotagoSkIn = None
                    elif self.fotagoSkOut.tar.vl_sold_is_final_linked_cou: #If the output is already connected somewhere, even by disabled links (which are absent here due to soldering).
                        for lk in self.fotagoSkOut.tar.vl_sold_links_final:
                            if lk.to_socket==self.fotagoSkIn.tar: #If the nearest input is one of the output's connections, reset it: the "desired" connection already exists.
                                self.fotagoSkIn = None
                                #The "self.fotagoSkIn" used in the check above is reset, so we must exit; otherwise the next iteration would read from a nonexistent element.
                                break
                    CheckUncollapseNodeAndReNext(nd, self, cond=self.fotagoSkIn, flag=False) #"Mainstream" collapse handling.
            break #Only the first nearest satisfying the conditions should be processed; otherwise the result would be the farthest.
    def ModalMouseNext(self, event, prefs):
        if event.type==prefs.vltRepickKey:
            self.repickState = event.value=='PRESS'
            if self.repickState: #Duplicated from below; couldn't find a way to do it in one pass.
                self.NextAssignmentRoot(True)
        else:
            match event.type:
                case 'MOUSEMOVE':
                    if self.repickState: #Note: requires existence; the caller's responsibility.
                        self.NextAssignmentRoot(True)
                    else:
                        self.NextAssignmentRoot(False)
                case self.kmi.type|'ESC':
                    if event.value=='RELEASE':
                        return True
        return False
    def MatterPurposePoll(self):
        return self.fotagoSkOut and self.fotagoSkIn
    def MatterPurposeTool(self, event, prefs, tree):
        sko = self.fotagoSkOut.tar
        ski = self.fotagoSkIn.tar
        ##
        tree.links.new(sko, ski) #The most important line is low-level again.
        ##
        if ski.is_multi_input: #If multi-input, implement a sensible connection order.
            #My personal wish, fixing odd behavior and making it logically expected. Why are the last connections made via the API put at the start?
            list_skLinks = []
            for lk in ski.vl_sold_links_final:
                #Remember all existing links by sockets and delete them:
                list_skLinks.append((lk.from_socket, lk.to_socket, lk.is_muted))
                tree.links.remove(lk)
            #Before b3.5 the handling below was needed so the new group io wasn't created twice.
            #Without it Blender either crashes or the link from the virtual socket into the multi-input becomes invalid.
            if sko.bl_idname=='NodeSocketVirtual':
                sko = sko.node.outputs[-2]
            tree.links.new(sko, ski) #Connect the current one first.
            for li in list_skLinks: #Restore the remembered ones. todo0VV for old version support: it used to be [:-1], because the last one in the list was already the desired one connected on the line above.
                tree.links.new(li[0], li[1]).is_muted = li[2]
        VlrtRememberLastSockets(sko, ski) #Remember the sockets for VLRT; they are now the "last used" ones.
        if prefs.vltSelectingInvolved:
            for nd in tree.nodes:
                nd.select = False
            sko.node.select = True
            ski.node.select = True
            tree.nodes.active = sko.node #Not sure why this one; could have been from ski. Making it an option is not great either.
    def InitTool(self, event, prefs, tree):
        self.fotagoSkOut = None
        self.fotagoSkIn = None
        self.repickState = False
        self.isFirstCling = False #For SkPriorityIgnoreCheck and re-picking virtual sockets.
        if prefs.vltDeselectAllNodes:
            bpy.ops.node.select_all(action='DESELECT')
            tree.nodes.active = None
    @staticmethod
    def LyDrawInAddonDiscl(col, prefs):
        LyAddKeyTxtProp(col, prefs,'vltRepickKey')
        LyAddLeftProp(col, prefs,'vltReroutesCanInAnyType')
        LyAddLeftProp(col, prefs,'vltDeselectAllNodes')
        LyAddLeftProp(col, prefs,'vltPriorityIgnoring')
        LyAddLeftProp(col, prefs,'vltSelectingInvolved')

SmartAddToRegAndAddToKmiDefs(VoronoiLinkerTool, "##A_RIGHTMOUSE") #shortcut for voronoi-linker function.
dict_setKmiCats['grt'].add(VoronoiLinkerTool.bl_idname)

fitVltPiDescr = "High-level ignoring of \"annoying\" sockets during first search. (Currently, only the \"Alpha\" socket of the image nodes)"
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vltRepickKey: bpy.props.StringProperty(name="Repick Key", default='LEFT_ALT')
    vltReroutesCanInAnyType: bpy.props.BoolProperty(name="Reroutes can be connected to any type", default=True)
    vltDeselectAllNodes:     bpy.props.BoolProperty(name="Deselect all nodes on activate",        default=False)
    vltPriorityIgnoring:     bpy.props.BoolProperty(name="Priority ignoring",                     default=False, description=fitVltPiDescr)
    vltSelectingInvolved:    bpy.props.BoolProperty(name="Selecting involved nodes",              default=False)

#Fast mathematics.
#Get a GCD with the desired operation and automatic connection to the sockets, thanks to the power of VL'A.
#Unexpectedly for me it turned out that the pie could draw a regular layout. From which I added an additional type of pie "for control".
#And I myself will use it myself, because during the time that is saved with a double pie, somehow it still cannot be relaxed.

#The important aesthetic value of a double pie is visual non -reloading options. Instead of dumping everything at once, they show only 8 pieces at a time.

#Todo00 with the advent of popularity, see who uses a quick pie, and then annihize it as unnecessary; It was pointless to crucify about him. MB Poll (Voting) do on BA.
#Notice for me: keep the support of a double pie to the hell, for aesthetics. But I want to cut it every time more than D:

#It would be thoughtless to scatter them as it hit, so I tried to observe some logical sequence. For example, arranging pairs in meaning diametrically opposite.
#The blender pie has elements as follows: left, right, bottom, top, after which the classic constructive filling.
#"Compatible ..." - so that the vectors and mathematics have the same operations in the same places (except trigonometric).
#With the exception of primitives, where super obvious logic is traced (right - plus - add, left - minus - sub; everything is on the numerical axis), left and bottom are simpler than the back side.
#For example, Length is easier than Distance. All the rest are not obvious and not oriented as it turned out.

#Only for tidiness and aesthetics in the tree.
#For those bothered by dangling empty output sockets or unused zero-value inputs (0.0, black, etc.).
fitVhtModeItems = ( ('NODE',      "Auto-node",    "Automatically processing of hiding of sockets for a node"),
                    ('SOCKET',    "Socket",       "Hiding the socket"),
                    ('SOCKETVAL', "Socket value", "Switching the visibility of a socket contents") )
class VoronoiHiderTool(VoronoiToolAny):
    bl_idname = 'node.voronoi_hider'
    bl_label = "Voronoi Hider"
    usefulnessForCustomTree = True
    usefulnessForUndefTree = True
    toolMode: bpy.props.EnumProperty(name="Mode", default='SOCKET', items=fitVhtModeItems)
    isTriggerOnCollapsedNodes: bpy.props.BoolProperty(name="Trigger on collapsed nodes", default=True)
    def CallbackDrawTool(self, drata):
        self.TemplateDrawAny(drata, self.fotagoAny, cond=self.toolMode=='NODE')
    def NextAssignmentTool(self, _isFirstActivation, prefs, tree):
        self.fotagoAny = None
        for ftgNd in self.ToolGetNearestNodes():
            nd = ftgNd.tar
            if (not self.isTriggerOnCollapsedNodes)and(nd.hide):
                continue
            if nd.type=='REROUTE': #Reroutes are skipped for this tool, for obvious reasons.
                continue
            self.fotagoAny = ftgNd
            match self.toolMode:
                case 'SOCKET'|'SOCKETVAL':
                    #In socket mode collapse handling is the same as for all tools.
                    list_ftgSksIn, list_ftgSksOut = self.ToolGetNearestSockets(nd)
                    def GetNotLinked(list_ftgSks): #Findanysk.
                        for ftg in list_ftgSks:
                            if not ftg.tar.vl_sold_is_final_linked_cou:
                                return ftg
                    ftgSkIn = GetNotLinked(list_ftgSksIn)
                    ftgSkOut = GetNotLinked(list_ftgSksOut)
                    if self.toolMode=='SOCKET':
                        self.fotagoAny = MinFromFtgs(ftgSkOut, ftgSkIn)
                    else:
                        self.fotagoAny = ftgSkIn
                    CheckUncollapseNodeAndReNext(nd, self, cond=self.fotagoAny) #In socket mode a redraw is needed too, since the node of the picked socket may be collapsed.
                case 'NODE':
                    #In node mode it makes no difference whether all nodes under the cursor are expanded.
                    if prefs.vhtIsToggleNodesOnDrag:
                        if self.firstResult is None:
                            #If activation changed nothing for the node, hiding is preferred to expanding for the rest; the current concept can't express this,
                            #the information simply isn't there. So it is implemented locally here instead of changing the implementation itself.
                            LGetVisSide = lambda puts: [sk for sk in puts if sk.enabled and not sk.hide]
                            list_visibleSks = [LGetVisSide(nd.inputs), LGetVisSide(nd.outputs)]
                            self.firstResult = HideFromNode(prefs, nd, True)
                            HideFromNode(prefs, nd, self.firstResult, True) #Note: change it for the node (for the check below), but don't touch 'self.firstResult'.
                            if list_visibleSks==[LGetVisSide(nd.inputs), LGetVisSide(nd.outputs)]:
                                self.firstResult = True
                        HideFromNode(prefs, nd, self.firstResult, True)
                        #See the wiki for why the isReDrawAfterChange option was removed.
                        #Todo0v6SF: the only possible solution is to modify the node _after_ drawing one frame.
                        #i.e. attach to the new node for one frame, then process it together with searching for a new node and drawing to it (as in the wiki example).
            break
    def MatterPurposeTool(self, event, prefs, tree):
        match self.toolMode:
            case 'NODE':
                if not prefs.vhtIsToggleNodesOnDrag:
                    #When hiding sockets, information about all of them is needed, so this runs twice: the first pass collects, the second executes.
                    HideFromNode(prefs, self.fotagoAny.tar, HideFromNode(prefs, self.fotagoAny.tar, True), True)
            case 'SOCKET':
                self.fotagoAny.tar.hide = True
            case 'SOCKETVAL':
                self.fotagoAny.tar.hide_value = not self.fotagoAny.tar.hide_value
    def InitTool(self, event, prefs, tree):
        self.firstResult = None #Take the "collapse" or "expand" action from the first node, then apply it to all the others encountered.
    @staticmethod
    def LyDrawInAddonDiscl(col, prefs):
        LyAddHandSplitProp(col, prefs,'vhtHideBoolSocket')
        LyAddHandSplitProp(col, prefs,'vhtHideHiddenBoolSocket')
        LyAddHandSplitProp(col, prefs,'vhtNeverHideGeometry')
        LyAddHandSplitProp(col, prefs,'vhtIsUnhideVirtual', forceBoolean=2)
        LyAddLeftProp(col, prefs,'vhtIsToggleNodesOnDrag')

SmartAddToRegAndAddToKmiDefs(VoronoiHiderTool, "S##_E", {'toolMode':'SOCKET'})
SmartAddToRegAndAddToKmiDefs(VoronoiHiderTool, "##A_E", {'toolMode':'SOCKETVAL'})
SmartAddToRegAndAddToKmiDefs(VoronoiHiderTool, "#C#_E", {'toolMode':'NODE'})
dict_setKmiCats['oth'].add(VoronoiHiderTool.bl_idname)

list_itemsProcBoolSocket = [('ALWAYS',"Always","Always"), ('IF_FALSE',"If false","If false"), ('NEVER',"Never","Never"), ('IF_TRUE',"If true","If true")]

class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vhtHideBoolSocket:       bpy.props.EnumProperty(name="Hide boolean sockets",             default='IF_FALSE', items=list_itemsProcBoolSocket)
    vhtHideHiddenBoolSocket: bpy.props.EnumProperty(name="Hide hidden boolean sockets",      default='ALWAYS',   items=list_itemsProcBoolSocket)
    vhtNeverHideGeometry:    bpy.props.EnumProperty(name="Never hide geometry input socket", default='FALSE',    items=( ('FALSE',"False","False"), ('ONLY_FIRST',"Only first","Only first"), ('TRUE',"True","True") ))
    vhtIsUnhideVirtual:      bpy.props.BoolProperty(name="Unhide virtual sockets",           default=False)
    vhtIsToggleNodesOnDrag:  bpy.props.BoolProperty(name="Toggle nodes on drag",             default=True)

dict_toolLangSpecifDataPool[VoronoiHiderTool, ru_RU] = "Инструмент для наведения порядка и эстетики в дереве.\nСкорее всего 90% уйдёт на использование автоматического сокрытия нодов."

def HideFromNode(prefs, ndTarget, lastResult, isCanDo=False): #Originally my personal utility, created before VL.
    set_equestrianHideVirtual = {'GROUP_INPUT','SIMULATION_INPUT','SIMULATION_OUTPUT','REPEAT_INPUT','REPEAT_OUTPUT'}
    scoGeoSks = 0 #For CheckSkZeroDefaultValue().
    def CheckSkZeroDefaultValue(sk): #Shader and Virtual are always True, Geometry depends on addon settings.
        match sk.type: #Sorted in descending order of complexity.
            case 'GEOMETRY':
                match prefs.vhtNeverHideGeometry: #Meant for outputs too, but too lazy, and there is also `GeometryNodeBoundBox`...
                    case 'FALSE': return True
                    case 'TRUE': return False
                    case 'ONLY_FIRST':
                        nonlocal scoGeoSks
                        scoGeoSks += 1
                        return scoGeoSks!=1
            case 'VALUE':
                #Todo1v6: when needed, add a list of configurable targeted hiding rules, evaluated via Python.
                #^ dict[socket blid]:{set of names}. Also figure out how to pass default_value.
                if (GetSkLabelName(sk) in {'Alpha', 'Factor'})and(sk.default_value==1): #Some float sockets would benefit from a targeted check too.
                    return True
                return sk.default_value==0
            case 'VECTOR':
                if (GetSkLabelName(sk)=='Scale')and(sk.default_value[0]==1)and(sk.default_value[1]==1)and(sk.default_value[2]==1):
                    return True #'GeometryNodeTransform' used to be annoying, and eventually it piled up.
                return (sk.default_value[0]==0)and(sk.default_value[1]==0)and(sk.default_value[2]==0) #Note: `sk.default_value==(0,0,0)` doesn't work.
            case 'BOOLEAN':
                if not sk.hide_value: #Too lazy to solder, everything is handled directly.
                    match prefs.vhtHideBoolSocket:
                        case 'ALWAYS':   return True
                        case 'NEVER':    return False
                        case 'IF_TRUE':  return sk.default_value
                        case 'IF_FALSE': return not sk.default_value
                else:
                    match prefs.vhtHideHiddenBoolSocket:
                        case 'ALWAYS':   return True
                        case 'NEVER':    return False
                        case 'IF_TRUE':  return sk.default_value
                        case 'IF_FALSE': return not sk.default_value
            case 'RGBA':
                return (sk.default_value[0]==0)and(sk.default_value[1]==0)and(sk.default_value[2]==0) #The 4th component is ignored; it can be anything.
            case 'INT':
                return sk.default_value==0
            case 'STRING'|'OBJECT'|'MATERIAL'|'COLLECTION'|'TEXTURE'|'IMAGE': #Note: STRING differs from the others but is handled identically.
                return not sk.default_value
            case _:
                return True
    if lastResult: #The result of the previous analysis: whether any sockets would change state. Needed for 'isCanDo'.
        def CheckAndDoForIo(puts, LMainCheck):
            success = False
            for sk in puts:
                if (sk.enabled)and(not sk.hide)and(not sk.vl_sold_is_final_linked_cou)and(LMainCheck(sk)): #The hiding core is here, in the first two checks.
                    success |= not sk.hide #Here success means whether it will be hidden.
                    if isCanDo:
                        sk.hide = True
            return success
        #If virtual sockets were created manually, don't hide them. But if there is more than one group input, hide anyway.
        #LVirtual was originally "LCheckOver", a check "on top" with targeted extra conditions. Only virtual-socket conditions accumulated, so it was renamed.
        isMoreNgInputs = False if ndTarget.type!='GROUP_INPUT' else length([True for nd in ndTarget.id_data.nodes if nd.type=='GROUP_INPUT'])>1
        LVirtual = lambda sk: not( (sk.bl_idname=='NodeSocketVirtual')and #This lambda is a targeted non-hiding for virtual sockets
                                   (sk.node.type in {'GROUP_INPUT','GROUP_OUTPUT'})and #of the io "equestrians",
                                   (sk!=( sk.node.outputs if sk.is_output else sk.node.inputs )[-1])and #that are not the last (the point of it),
                                   (not isMoreNgInputs) ) #and when there is only one GROUP_INPUT in the tree.
        #The core in the three lines below:
        success = CheckAndDoForIo(ndTarget.inputs, lambda sk: CheckSkZeroDefaultValue(sk)and(LVirtual(sk)) ) #For inputs: the mainstream check of their values, plus virtual sockets.
        if any(True for sk in ndTarget.outputs if (sk.enabled)and(sk.vl_sold_is_final_linked_cou)): #If at least one socket is connected outside
            success |= CheckAndDoForIo(ndTarget.outputs, lambda sk: LVirtual(sk) ) #For outputs only the virtual check matters, if the node turned out to be an equestrian.
        else:
            #Toggle the last virtual one anyway, even without outside connections.
            if ndTarget.type in set_equestrianHideVirtual: #Note: 'GROUP_OUTPUT' is useless here; everything is hidden by value.
                if ndTarget.outputs: #Instead of a for loop, to read from the last one.
                    sk = ndTarget.outputs[-1]
                    if sk.bl_idname=='NodeSocketVirtual':
                        success |= not sk.hide #Same as in CheckAndDoForIo().
                        if isCanDo:
                            sk.hide = True
        return success #The harvest from the two CheckAndDoForIo() calls.
    elif isCanDo: #Otherwise expand everything.
        success = False
        for puts in [ndTarget.inputs, ndTarget.outputs]:
            for sk in puts:
                success |= sk.hide #Here success means whether it will be expanded.
                sk.hide = (sk.bl_idname=='NodeSocketVirtual')and(not prefs.vhtIsUnhideVirtual)
        return success

#"Mass linker" -- like the linker, but many at once.
#See the wiki on GitHub for 5 usage examples of the mass linker. Let me know if you find another unusual use for this tool.

class VestData:
    list_enumProps = [] #For soldering, and a check before the call whether there is anything at all.
    nd = None
    boxScale = 1.0 #If forgotten to be set, at least the box won't collapse to zero.
    isDarkStyle = False
    isDisplayLabels = False
    isPieChoice = False

class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vestIsToggleNodesOnDrag: bpy.props.BoolProperty(name="Toggle nodes on drag", default=True)
    ##
    vestBoxScale:            bpy.props.FloatProperty(name="Box scale",           default=1.5, min=1.0, max=2.0, subtype="FACTOR")
    vestDisplayLabels:       bpy.props.BoolProperty(name="Display enum names",   default=True)
    vestDarkStyle:           bpy.props.BoolProperty(name="Dark style",           default=False)

#See: VlrtData, VlrtRememberLastSockets() and NewLinkHhAndRemember().

def FindAnySk(nd, list_ftgSksIn, list_ftgSksOut): #Todo0NA: needs generalization, with a lambda, and an outer loop over lists instead of two loops.
    ftgSkOut, ftgSkIn = None, None
    for ftg in list_ftgSksOut:
        if (ftg.blid!='NodeSocketVirtual')and(Equestrian.IsSimRepCorrectSk(nd, ftg.tar)): #todo1v6: this function is always used together with !=NodeSocketVirtual; the topology needs rework.
            ftgSkOut = ftg
            break
    for ftg in list_ftgSksIn:
        if (ftg.blid!='NodeSocketVirtual')and(Equestrian.IsSimRepCorrectSk(nd, ftg.tar)):
            ftgSkIn = ftg
            break
    return MinFromFtgs(ftgSkOut, ftgSkIn)

fitVitModeItems = ( ('COPY',   "Copy",   "Copy a socket name to clipboard"),
                    ('PASTE',  "Paste",  "Paste the contents of clipboard into an interface name"),
                    ('SWAP',   "Swap",   "Swap a two interfaces"),
                    ('FLIP',   "Flip",   "Move the interface to a new location, shifting everyone else"),
                    ('NEW',    "New",    "Create an interface using virtual sockets"),
                    ('CREATE', "Create", "Create an interface from a selected socket, and paste it into a specified location") )

class VlnstData:
    lastLastExecError = "" #For user editing of vlnstLastExecError: can't be added or changed, but can be deleted.
    isUpdateWorking = False
def VlnstUpdateLastExecError(self, _context):
    if VlnstData.isUpdateWorking:
        return
    VlnstData.isUpdateWorking = True
    if not VlnstData.lastLastExecError:
        self.vlnstLastExecError = ""
    elif self.vlnstLastExecError:
        if self.vlnstLastExecError!=VlnstData.lastLastExecError: #Note: beware of stack overflow.
            self.vlnstLastExecError = VlnstData.lastLastExecError
    else:
        VlnstData.lastLastExecError = ""
    VlnstData.isUpdateWorking = False
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vlnstLastExecError: bpy.props.StringProperty(name="Last exec error", default="", update=VlnstUpdateLastExecError)

#It turned out my old idea for a "Lazy Continuation" tool is encapsulated in this tool.
#This tool is the same as ^ (where a socket and a node uniquely determined the next node), only for two sockets, with more features!

lzAny = '!any'
class LazyKey():
    def __init__(self, fnb, fst, fsn, fsg, snb=lzAny, sst=lzAny, ssn=lzAny, ssg=lzAny):
        self.firstNdBlid = fnb
        self.firstSkBlid = dict_typeSkToBlid.get(fst, fst)
        self.firstSkName = fsn
        self.firstSkGend = fsg
        self.secondNdBlid = snb
        self.secondSkBlid = dict_typeSkToBlid.get(sst, sst)
        self.secondSkName = ssn
        self.secondSkGend = ssg
class LazyNode():
    #Black magic: with __init__(list_props=[]), setting nd.list_props += [..] on one changes it for all in lzSt.
    def __init__(self, blid, list_props, ofsPos=(0,0), hhoSk=0, hhiSk=0):
        self.blid = blid
        #list_props also handles sockets.
        #Socket references (in list_props and lzHh_Sk) are index+1, with the sign denoting the side; so 0 is unused.
        self.list_props = list_props
        self.lzHhOutSk = hhoSk
        self.lzHhInSk = hhiSk
        self.locloc = Vec2(ofsPos) #"Local location"; and an offset from the world center.
class LazyStencil():
    def __init__(self, key, csn=2, name="", prior=0.0):
        self.lzkey = key
        self.prior = prior #The higher, the more important.
        self.name = name
        self.trees = {} #This also looks like part of the key.
        self.isTwoSkNeeded = csn==2
        self.list_nodes = []
        self.list_links = [] #Ordinal node / socket, and the same for the input.
        self.isSameLink = False
        self.txt_exec = ""

list_vlnstDataPool = []

#Database:
lzSt = LazyStencil(LazyKey(lzAny,'RGBA','Color',True, lzAny,'VECTOR','Normal',False), 2, "Fast Color NormalMap")
lzSt.trees = {'ShaderNodeTree'}
lzSt.list_nodes.append( LazyNode('ShaderNodeNormalMap', [], hhiSk=-2, hhoSk=1) )
lzSt.txt_exec = "skFirst.node.image.colorspace_settings.name = prefs.vlnstNonColorName"
list_vlnstDataPool.append(lzSt)
##
lzSt = LazyStencil(LazyKey(lzAny,'RGBA','Color',True, lzAny,'VALUE',lzAny,False), 2, "Lazy Non-Color data to float socket")
lzSt.trees = {'ShaderNodeTree'}
lzSt.isSameLink = True
lzSt.txt_exec = "skFirst.node.image.colorspace_settings.name = prefs.vlnstNonColorName"
list_vlnstDataPool.append(lzSt)
##
lzSt = LazyStencil(LazyKey(lzAny,'RGBA','Color',False), 1, "NW TexCord Parody")
lzSt.trees = {'ShaderNodeTree'}
lzSt.list_nodes.append( LazyNode('ShaderNodeTexImage', [(2,'hide',True)], hhoSk=-1) )
lzSt.list_nodes.append( LazyNode('ShaderNodeMapping', [(-1,'hide_value',True)], ofsPos=(-180,0)) )
lzSt.list_nodes.append( LazyNode('ShaderNodeUVMap', [('width',140)], ofsPos=(-360,0)) )
lzSt.list_links += [ (1,0,0,0),(2,0,1,0) ]
list_vlnstDataPool.append(lzSt)
lzSt = copy.deepcopy(lzSt)
lzSt.lzkey.firstSkName = "Base Color"
list_vlnstDataPool.append(lzSt)
##
lzSt = LazyStencil(LazyKey(lzAny,'VECTOR','Vector',False), 1, "NW TexCord Parody Half")
lzSt.trees = {'ShaderNodeTree'}
lzSt.list_nodes.append( LazyNode('ShaderNodeMapping', [(-1,'hide_value',True)], hhoSk=-1, ofsPos=(-180,0)) )
lzSt.list_nodes.append( LazyNode('ShaderNodeUVMap', [('width',140)], ofsPos=(-360,0)) )
lzSt.list_links += [ (1,0,0,0) ]
list_vlnstDataPool.append(lzSt)
##
lzSt = LazyStencil(LazyKey(lzAny,'RGBA',lzAny,True, lzAny,'SHADER',lzAny,False), 2, "Insert Emission")
lzSt.trees = {'ShaderNodeTree'}
lzSt.list_nodes.append( LazyNode('ShaderNodeEmission', [], hhiSk=-1, hhoSk=1) )
list_vlnstDataPool.append(lzSt)
##
lzSt = LazyStencil(LazyKey('ShaderNodeBackground','RGBA','Color',False), 1, "World env texture", prior=1.0)
lzSt.trees = {'ShaderNodeTree'}
lzSt.list_nodes.append( LazyNode('ShaderNodeTexEnvironment', [], hhoSk=-1) )
lzSt.list_nodes.append( LazyNode('ShaderNodeMapping', [(-1,'hide_value',True)], ofsPos=(-180,0)) )
lzSt.list_nodes.append( LazyNode('ShaderNodeTexCoord', [('show_options',False)], ofsPos=(-360,0)) )
lzSt.list_links += [ (1,0,0,0),(2,3,1,0) ]
list_vlnstDataPool.append(lzSt)
##

list_vlnstDataPool.sort(key=lambda a:a.prior, reverse=True)

def DoLazyStencil(tree, skFirst, skSecond, lzSten):
    list_result = []
    firstCenter = None
    for li in lzSten.list_nodes:
        nd = tree.nodes.new(li.blid)
        nd.location += li.locloc
        list_result.append(nd)
        for pr in li.list_props:
            if length(pr)==2:
                setattr(nd, pr[0], pr[1])
            else:
                setattr( (nd.outputs if pr[0]>0 else nd.inputs)[abs(pr[0])-1], pr[1], pr[2] )
        if li.lzHhOutSk:
            tree.links.new(nd.outputs[abs(li.lzHhOutSk)-1], skFirst if li.lzHhOutSk<0 else skSecond)
        if li.lzHhInSk:
            tree.links.new(skFirst if li.lzHhInSk<0 else skSecond, nd.inputs[abs(li.lzHhInSk)-1])
    #For a single node this would do, but given the variety and flexibility it is probably better to connect in raw form without NewLinkHhAndRemember().
    for li in lzSten.list_links:
        tree.links.new(list_result[li[0]].outputs[li[1]], list_result[li[2]].inputs[li[3]])
    if lzSten.isSameLink:
        tree.links.new(skFirst, skSecond)
    return list_result
def LzCompare(a, b):
    return (a==b)or(a==lzAny)
def LzNodeDoubleCheck(zk, a, b): return LzCompare(zk.firstNdBlid,            a.bl_idname if a else "") and LzCompare(zk.secondNdBlid,            b.bl_idname if b else "")
def LzTypeDoubleCheck(zk, a, b): return LzCompare(zk.firstSkBlid, SkConvertTypeToBlid(a) if a else "") and LzCompare(zk.secondSkBlid, SkConvertTypeToBlid(b) if b else "") #Not 'type' but blids; for addon trees.
def LzNameDoubleCheck(zk, a, b): return LzCompare(zk.firstSkName,      GetSkLabelName(a) if a else "") and LzCompare(zk.secondSkName,      GetSkLabelName(b) if b else "")
def LzGendDoubleCheck(zk, a, b): return LzCompare(zk.firstSkGend,            a.is_output if a else "") and LzCompare(zk.secondSkGend,            b.is_output if b else "")
def LzLazyStencil(prefs, tree, skFirst, skSecond):
    if not skFirst:
        return []
    ndOut = skFirst.node
    ndIn = skSecond.node if skSecond else None
    for li in list_vlnstDataPool:
        if (li.isTwoSkNeeded)^(not skSecond): #Must have no second socket for one, or have one for two.
            if (not li.trees)or(tree.bl_idname in li.trees): #Must support the tree type.
                zk = li.lzkey
                if LzNodeDoubleCheck(zk, ndOut, ndIn): #Node match.
                    for cyc in (False, True):
                        skF = skFirst
                        skS = skSecond
                        if cyc: #Both outputs and both inputs, but different genders can come in a different order; the permutation matters for the txt_exec contents.
                            skF, skS = skSecond, skFirst
                        if LzTypeDoubleCheck(zk, skF, skS): #Socket blid match.
                            if LzNameDoubleCheck(zk, skF, skS): #Socket names/labels.
                                if LzGendDoubleCheck(zk, skF, skS): #Genders.
                                    result = DoLazyStencil(tree, skF, skS, li)
                                    if li.txt_exec:
                                        try:
                                            exec(li.txt_exec) #Alert! exec is used, but don't panic: the source is internal, so it is safe.
                                        except Exception as ex:
                                            VlnstData.lastLastExecError = str(ex)
                                            prefs.vlnstLastExecError = VlnstData.lastLastExecError
                                    return result
def VlnstLazyTemplate(prefs, tree, skFirst, skSecond, cursorLoc):
    list_nodes = LzLazyStencil(prefs, tree, skFirst, skSecond)
    if list_nodes:
        bpy.ops.node.select_all(action='DESELECT')
        firstOffset = cursorLoc-list_nodes[0].location
        for nd in list_nodes:
            nd.select = True
            nd.location += firstOffset
        bpy.ops.node.translate_attach('INVOKE_DEFAULT')

class VoronoiDummyTool(VoronoiToolSk): #Template for quickly (and conveniently?) adding a new tool.
    bl_idname = 'node.voronoi_dummy'
    bl_label = "Voronoi Dummy"
    usefulnessForCustomTree = True
    isDummy: bpy.props.BoolProperty(name="Dummy", default=False)
    def CallbackDrawTool(self, drata):
        TemplateDrawSksToolHh(drata, self.fotagoSk)
    def NextAssignmentTool(self, _isFirstActivation, prefs, tree):
        self.fotagoSk = None
        for ftgNd in self.ToolGetNearestNodes():
            nd = ftgNd.tar
            if nd.type=='REROUTE':
                continue
            list_ftgSksIn, list_ftgSksOut = self.ToolGetNearestSockets(nd)
            ftgSkIn = list_ftgSksIn[0] if list_ftgSksIn else None
            ftgSkOut = list_ftgSksOut[0] if list_ftgSksOut else None
            self.fotagoSk = MinFromFtgs(ftgSkOut, ftgSkIn)
            CheckUncollapseNodeAndReNext(nd, self, cond=self.fotagoSk, flag=False)
            break
        #todo0NA: idea for when criteria differ for isFirstActivation and the second one is right next to the first: explicitly (and forcibly) compare with itself and cancel.
    def MatterPurposePoll(self):
        return not not self.fotagoSk
    def MatterPurposeTool(self, event, prefs, tree):
        sk = self.fotagoSk.tar
        sk.name = sk.name if (sk.name)and(sk.name[0]=="\"") else f'"{sk.name}"'
        sk.node.label = "Hi i am vdt. See source code"
        VlrtRememberLastSockets(sk if sk.is_output else None, None)
    def InitTool(self, event, prefs, tree):
        self.fotagoSk = None
    @staticmethod
    def LyDrawInAddonDiscl(col, prefs):
        LyAddNiceColorProp(col, prefs,'vdtDummy')

#SmartAddToRegAndAddToKmiDefs(VoronoiDummyTool, "###_D", {'isDummy':True})
dict_setKmiCats['grt'].add(VoronoiDummyTool.bl_idname)

class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vdtDummy: bpy.props.StringProperty(name="Dummy", default="Dummy")

dict_toolLangSpecifDataPool[VoronoiDummyTool, ru_RU] = """"Ой дурачёк"."""

# =======

def GetVlKeyconfigAsPy(): #Taken from 'bl_keymap_utils.io'. No idea how it works.
    def Ind(num):
        return " "*num
    def keyconfig_merge(kc1, kc2):
        kc1_names = {km.name for km in kc1.keymaps}
        merged_keymaps = [(km, kc1) for km in kc1.keymaps]
        if kc1!=kc2:
            merged_keymaps.extend(
                (km, kc2)
                for km in kc2.keymaps
                if km.name not in kc1_names)
        return merged_keymaps
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.active
    class FakeKeyConfig:
        keymaps = []
    edited_kc = FakeKeyConfig()
    edited_kc.keymaps.append(GetUserKmNe())
    if kc!=wm.keyconfigs.default:
        export_keymaps = keyconfig_merge(edited_kc, kc)
    else:
        export_keymaps = keyconfig_merge(edited_kc, edited_kc)
    ##
    result = ""
    result += "list_keyconfigData = \\\n["
    sco = 0
    for km, _kc_x in export_keymaps:
        km = km.active()
        result += "("
        result += f"\"{km.name:s}\","+"\n"
        result += f"{Ind(2)}" "{"
        result += f"\"space_type\": '{km.space_type:s}'"
        result += f", \"region_type\": '{km.region_type:s}'"
        isModal = km.is_modal
        if isModal:
            result += ", \"modal\": True"
        result += "},"+"\n"
        result += f"{Ind(2)}" "{"
        result += f"\"items\":"+"\n"
        result += f"{Ind(3)}["
        for kmi in km.keymap_items:
            if not kmi.idname.startswith("node.voronoi_"):
                continue
            sco += 1
            if isModal:
                kmi_id = kmi.propvalue
            else:
                kmi_id = kmi.idname
            result += f"("
            kmi_args = bl_keymap_utils.io.kmi_args_as_data(kmi)
            kmi_data = bl_keymap_utils.io._kmi_attrs_or_none(4, kmi)
            result += f"\"{kmi_id:s}\""
            if kmi_data is None:
                result += f", "
            else:
                result += ",\n" f"{Ind(5)}"
            result += kmi_args
            if kmi_data is None:
                result += ", None),"+"\n"
            else:
                result += ","+"\n"
                result += f"{Ind(5)}" "{"
                result += kmi_data
                result += f"{Ind(6)}"
                result += "},\n" f"{Ind(5)}"
                result += "),"+"\n"
            result += f"{Ind(4)}"
        result += "],\n" f"{Ind(3)}"
        result += "},\n" f"{Ind(2)}"
        result += "),\n" f"{Ind(1)}"
    result += "]"+" #kmi count: "+str(sco)+"\n"
    result += "\n"
    result += "if True:"+"\n"
    result += "    import bl_keymap_utils"+"\n"
    result += "    import bl_keymap_utils.versioning"+"\n" #Black magic; seems to be the same as with "gpu_extras".
    result += "    kc = bpy.context.window_manager.keyconfigs.active"+"\n"
    result += f"    kd = bl_keymap_utils.versioning.keyconfig_update(list_keyconfigData, {bpy.app.version_file!r})"+"\n"
    result += "    bl_keymap_utils.io.keyconfig_init_from_data(kc, kd)"
    return result
def GetVaSettAsPy(prefs):
    set_ignoredAddonPrefs = {'bl_idname', 'vaUiTabs', 'vaInfoRestore', 'dsIsFieldDebug', 'dsIsTestDrawing', #tovo2v6: are these all?
                             'vaKmiMainstreamDiscl', 'vaKmiOtjersDiscl', 'vaKmiSpecialDiscl', 'vaKmiQqmDiscl', 'vaKmiCustomDiscl'}
    for cls in dict_vtClasses:
        set_ignoredAddonPrefs.add(cls.disclBoxPropName)
        set_ignoredAddonPrefs.add(cls.disclBoxPropNameInfo)
    txt_vasp = ""
    txt_vasp += "#Exported/Importing addon settings for Voronoi Linker v"+txtAddonVer+"\n"
    import datetime
    txt_vasp += f"#Generated "+datetime.datetime.now().strftime("%Y.%m.%d")+"\n"
    txt_vasp += "\n"
    txt_vasp += "import bpy\n"
    #Construct the changed addon settings:
    txt_vasp += "\n"
    txt_vasp += "#Addon prefs:\n"
    txt_vasp += f"prefs = bpy.context.preferences.addons['{voronoiAddonName}'].preferences"+"\n\n"
    txt_vasp += "def SetProp(att, val):"+"\n"
    txt_vasp += "    if hasattr(prefs, att):"+"\n"
    txt_vasp += "        setattr(prefs, att, val)"+"\n\n"
    def AddAndProc(txt):
        nonlocal txt_vasp
        len = txt.find(",")
        txt_vasp += txt.replace(", ",","+" "*(42-len), 1)
    for pr in prefs.rna_type.properties:
        if not pr.is_readonly:
            #'_BoxDiscl' entries are not ignored; let them be.
            if pr.identifier not in set_ignoredAddonPrefs:
                isArray = getattr(pr,'is_array', False)
                if isArray:
                    isDiff = not not [li for li in zip(pr.default_array, getattr(prefs, pr.identifier)) if li[0]!=li[1]]
                else:
                    isDiff = pr.default!=getattr(prefs, pr.identifier)
                if (True)or(isDiff): #Saving only the difference is probably unsafe: unsaved properties might change their default value.
                    if isArray:
                        #txt_vasp += f"prefs.{li.identifier} = ({' '.join([str(li)+',' for li in arr])})\n"
                        list_vals = [str(li)+"," for li in getattr(prefs, pr.identifier)]
                        list_vals[-1] = list_vals[-1][:-1]
                        AddAndProc(f"SetProp('{pr.identifier}', ("+" ".join(list_vals)+"))\n")
                    else:
                        match pr.type:
                            case 'STRING': AddAndProc(f"SetProp('{pr.identifier}', \"{getattr(prefs, pr.identifier)}\")"+"\n")
                            case 'ENUM':   AddAndProc(f"SetProp('{pr.identifier}', '{getattr(prefs, pr.identifier)}')"+"\n")
                            case _:        AddAndProc(f"SetProp('{pr.identifier}', {getattr(prefs, pr.identifier)})"+"\n")
    #Construct all VL hotkeys:
    txt_vasp += "\n"
    txt_vasp += "#Addon keymaps:\n"
    #I don't know how to handle only changed hotkeys; that looks like a rabbit hole. tovo0v6
    #Too lazy to reverse-engineer '..\scripts\modules\bl_keymap_utils\io.py', so just save all of them.
    txt_vasp += GetVlKeyconfigAsPy() #This doesn't work; the restoring part of the generated script saves nothing, only a temporary effect.
    #Waiting for a hero to come and fix all this.
    return txt_vasp

def GetFirstUpperLetters(txt):
    txtUppers = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" #"".join([chr(cyc) for cyc in range(65, 91)])
    list_result = []
    for ch1, ch2 in zip(" "+txt, txt):
        if (ch1 not in txtUppers)and(ch2 in txtUppers): #/(?<=[^A-Z])[A-Z]/
            list_result.append(ch2)
    return "".join(list_result)
def SolderClsToolNames():
    for cls in dict_vtClasses:
        cls.vlTripleName = GetFirstUpperLetters(cls.bl_label)+"T" #Originally created "because it's cool", but now it's required; see SetPieData().
        cls.disclBoxPropName = cls.vlTripleName[:-1].lower()+"BoxDiscl"
        cls.disclBoxPropNameInfo = cls.disclBoxPropName+"Info"
SolderClsToolNames()

for cls in dict_vtClasses:
    exec(f"class VoronoiAddonPrefs(VoronoiAddonPrefs): {cls.disclBoxPropName}: bpy.props.BoolProperty(name=\"\", default=False)")
    exec(f"class VoronoiAddonPrefs(VoronoiAddonPrefs): {cls.disclBoxPropNameInfo}: bpy.props.BoolProperty(name=\"\", default=False)")

list_langDebEnumItems = []
for li in ["Free", "Special", "AddonPrefs"]+[cls.bl_label for cls in dict_vtClasses]:
    list_langDebEnumItems.append( (li.upper(), GetFirstUpperLetters(li), "") )

def VaUpdateTestDraw(self, context):
    TestDraw.Toggle(context, self.dsIsTestDrawing)
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vaLangDebDiscl: bpy.props.BoolProperty(name="Language bruteforce debug", default=False)
    vaLangDebEnum: bpy.props.EnumProperty(name="LangDebEnum", default='FREE', items=list_langDebEnumItems)
    dsIsFieldDebug: bpy.props.BoolProperty(name="Field debug", default=False)
    dsIsTestDrawing: bpy.props.BoolProperty(name="Testing draw", default=False, update=VaUpdateTestDraw)
    dsIncludeDev: bpy.props.BoolProperty(name="IncludeDev", default=False)

#A small list of my personal wishes (in order of integration) that migrated from my other personal addons into VL:
#Hider
#QuickMath and JustMathPie
#Warper
#RANTO

def Prefs():
    return bpy.context.preferences.addons[voronoiAddonName].preferences

class VoronoiOpAddonTabs(bpy.types.Operator):
    bl_idname = 'node.voronoi_addon_tabs'
    bl_label = "VL Addon Tabs"
    bl_description = "VL's addon tab" #todo1v6: figure out how to translate differently for each tab.
    opt: bpy.props.StringProperty()
    def invoke(self, context, event):
        #if not self.opt: return {'CANCELLED'}
        prefs = Prefs()
        match self.opt:
            case 'GetPySett':
                context.window_manager.clipboard = GetVaSettAsPy(prefs)
            case 'AddNewKmi':
                GetUserKmNe().keymap_items.new("node.voronoi_",'D','PRESS').show_expanded = True
            case _:
                prefs.vaUiTabs = self.opt
        return {'FINISHED'}

def LyAddThinSep(where, scaleY):
    row = where.row(align=True)
    row.separator()
    row.scale_y = scaleY

class KmiCat():
    def __init__(self, propName='', set_kmis=set(), set_idn=set()):
        self.propName = propName
        self.set_kmis = set_kmis
        self.set_idn = set_idn
        self.sco = 0
class KmiCats:
    pass

vaUpdateSelfTgl = False
def VaUpdateDecorColSk(self, _context):
    global vaUpdateSelfTgl
    if vaUpdateSelfTgl:
        return
    vaUpdateSelfTgl = True
    self.vaDecorColSk = self.vaDecorColSkBack
    vaUpdateSelfTgl = False

fitTabItems = ( ('SETTINGS',"Settings",""), ('APPEARANCE',"Appearance",""), ('DRAW',"Draw",""), ('KEYMAP',"Keymap",""), ('INFO',"Info","") )#, ('DEV',"Dev","")
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    vaUiTabs: bpy.props.EnumProperty(name="Addon Prefs Tabs", default='SETTINGS', items=fitTabItems)
    vaInfoRestore:     bpy.props.BoolProperty(name="", description="This list is just a copy from the \"Preferences > Keymap\".\nResrore will restore everything \"Node Editor\", not just addon")
    #Box disclosures:
    vaKmiMainstreamDiscl: bpy.props.BoolProperty(name="The Great Trio ", default=True) #Note: the trailing space matters for translations.
    vaKmiOtjersDiscl:     bpy.props.BoolProperty(name="Others ", default=False)
    vaKmiSpecialDiscl:    bpy.props.BoolProperty(name="Specials ", default=False)
    vaKmiQqmDiscl:        bpy.props.BoolProperty(name="Quick quick math ", default=False)
    vaKmiCustomDiscl:     bpy.props.BoolProperty(name="Custom ", default=True)
    ##
    vaDecorLy:        bpy.props.FloatVectorProperty(name="DecorForLayout",   default=(0.01, 0.01, 0.01),   min=0, max=1, size=3, subtype='COLOR')
    vaDecorColSk:     bpy.props.FloatVectorProperty(name="DecorForColSk",    default=(1.0, 1.0, 1.0, 1.0), min=0, max=1, size=4, subtype='COLOR', update=VaUpdateDecorColSk)
    vaDecorColSkBack: bpy.props.FloatVectorProperty(name="vaDecorColSkBack", default=(1.0, 1.0, 1.0, 1.0), min = 0, max=1, size=4, subtype='COLOR')

class VoronoiAddonPrefs(VoronoiAddonPrefs):
    dsIsDrawText:   bpy.props.BoolProperty(name="Text",        default=True) #Considering VHT and VEST, this is now more about text in a frame than text from sockets.
    dsIsDrawMarker: bpy.props.BoolProperty(name="Markers",     default=True)
    dsIsDrawPoint:  bpy.props.BoolProperty(name="Points",      default=True)
    dsIsDrawLine:   bpy.props.BoolProperty(name="Line",        default=True)
    dsIsDrawSkArea: bpy.props.BoolProperty(name="Socket area", default=True)
    ##
    dsIsColoredText:   bpy.props.BoolProperty(name="Text",        default=True)
    dsIsColoredMarker: bpy.props.BoolProperty(name="Markers",     default=True)
    dsIsColoredPoint:  bpy.props.BoolProperty(name="Points",      default=True)
    dsIsColoredLine:   bpy.props.BoolProperty(name="Line",        default=True)
    dsIsColoredSkArea: bpy.props.BoolProperty(name="Socket area", default=True)
    dsIsColoredNodes:  bpy.props.BoolProperty(name="Nodes",       default=True)
    ##
    dsSocketAreaAlpha: bpy.props.FloatProperty(name="Socket area alpha", default=0.075, min=0.0, max=1.0, subtype="FACTOR")
    ##
    dsUniformColor:     bpy.props.FloatVectorProperty(name="Alternative uniform color", default=(0.632502, 0.408091, 0.174378, 0.9), min=0, max=1, size=4, subtype='COLOR') #0.65, 0.65, 0.65, 1.0
    dsUniformNodeColor: bpy.props.FloatVectorProperty(name="Alternative nodes color",   default=(0.069818, 0.054827, 0.629139, 0.9), min=0, max=1, size=4, subtype='COLOR') #1.0, 1.0, 1.0, 0.9
    dsCursorColor:      bpy.props.FloatVectorProperty(name="Cursor color",              default=(0.730461, 0.539480, 0.964686, 1.0), min=0, max=1, size=4, subtype='COLOR') #1.0, 1.0, 1.0, 1.0
    dsCursorColorAvailability: bpy.props.IntProperty(name="Cursor color availability", default=2, min=0, max=2, description="If a line is drawn to the cursor, color part of it in the cursor color.\n0 – Disable.\n1 – For one line.\n2 – Always")
    ##
    dsDisplayStyle: bpy.props.EnumProperty(name="Display frame style", default='CLASSIC', items=( ('CLASSIC',"Classic","Classic"), ('SIMPLIFIED',"Simplified","Simplified"), ('ONLY_TEXT',"Only text","Only text") ))
    dsFontFile:     bpy.props.StringProperty(name="Font file",    default='C:\Windows\Fonts\consola.ttf', subtype='FILE_PATH') #Linux users, please adjust the path.
    dsLineWidth:    bpy.props.FloatProperty( name="Line Width",   default=1.5, min=0.5, max=8.0, subtype="FACTOR")
    dsPointScale:   bpy.props.FloatProperty( name="Point scale",  default=1.0, min=0.0, max=3.0)
    dsFontSize:     bpy.props.IntProperty(   name="Font size",    default=28,  min=10,  max=48)
    dsMarkerStyle:  bpy.props.IntProperty(   name="Marker Style", default=0,   min=0,   max=2)
    ##
    dsManualAdjustment: bpy.props.FloatProperty(name="Manual adjustment",         default=-0.2, description="The Y-axis offset of text for this font") #https://blender.stackexchange.com/questions/312413/blf-module-how-to-draw-text-in-the-center
    dsPointOffsetX:     bpy.props.FloatProperty(name="Point offset X axis",       default=20.0,   min=-50.0, max=50.0)
    dsFrameOffset:      bpy.props.IntProperty(  name="Frame size",                default=0,      min=0,     max=24, subtype='FACTOR') #Note: it is important that this is an Int.
    dsDistFromCursor:   bpy.props.FloatProperty(name="Text distance from cursor", default=25.0,   min=5.0,   max=50.0)
    ##
    dsIsAlwaysLine:        bpy.props.BoolProperty(name="Always draw line",      default=False, description="Draw a line to the cursor even from a single selected socket")
    dsIsSlideOnNodes:      bpy.props.BoolProperty(name="Slide on nodes",        default=False)
    dsIsDrawNodeNameLabel: bpy.props.BoolProperty(name="Display text for node", default=True)
    ##
    dsIsAllowTextShadow: bpy.props.BoolProperty(       name="Enable text shadow", default=True)
    dsShadowCol:         bpy.props.FloatVectorProperty(name="Shadow color",       default=(0.0, 0.0, 0.0, 0.5), min=0,   max=1,  size=4, subtype='COLOR')
    dsShadowOffset:      bpy.props.IntVectorProperty(  name="Shadow offset",      default=(2,-2),               min=-20, max=20, size=2)
    dsShadowBlur:        bpy.props.IntProperty(        name="Shadow blur",        default=2,                    min=0,   max=2)
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    #I wanted to add this, but it would require changing everything to "sockets only", and getting node criteria is unclear.
    #The gain is unknown apart from aesthetics, so skip it.
    #A "sockets only" implementation might also be a potential rabbit hole.
    vSearchMethod: bpy.props.EnumProperty(name="Search method", default='SOCKET', items=( ('NODE_SOCKET',"Nearest node > nearest socket",""), ('SOCKET',"Only nearest socket","") )) #Not used anywhere, and probably never will be.
    vEdgePanFac: bpy.props.FloatProperty(name="Edge pan zoom factor", default=0.33, min=0.0, max=1.0, description="0.0 – Shift only; 1.0 – Scale only")
    vEdgePanSpeed: bpy.props.FloatProperty(name="Edge pan speed", default=1.0, min=0.0, max=2.5)
    vIsOverwriteZoomLimits: bpy.props.BoolProperty(name="Overwriting zoom limits", default=False)
    vOwZoomMin: bpy.props.FloatProperty(name="Zoom min", default=0.05,  min=0.0078125, max=1.0,  precision=3)
    vOwZoomMax: bpy.props.FloatProperty(name="Zoom max", default=2.301, min=1.0,       max=16.0, precision=3)

class VoronoiAddonPrefs(VoronoiAddonPrefs):
    def LyDrawTabSettings(self, where):
        def LyAddAddonBoxDiscl(where, who, att, *, txt=None, isWide=False, align=False):
            colBox = where.box().column(align=True)
            if LyAddDisclosureProp(colBox, who, att, txt=txt, active=False, isWide=isWide):
                rowTool = colBox.row()
                rowTool.separator()
                return rowTool.column(align=align)
            return None
        colMain = where.column()
        LyAddThinSep(colMain, 0.1)
        for cls in dict_vtClasses:
            if cls.canDrawInAddonDiscl:
                if colDiscl:=LyAddAddonBoxDiscl(colMain, self, cls.disclBoxPropName, txt=TxtClsBlabToolSett(cls), align=True):
                    cls.LyDrawInAddonDiscl(colDiscl, self)
    def LyDrawTabAppearance(self, where):
        colMain = where.column()
        #LyAddHandSplitProp(LyAddLabeledBoxCol(colMain, text="Main"), self,'vSearchMethod')
        ##
        colBox = LyAddLabeledBoxCol(colMain, text="Edge pan")
        LyAddHandSplitProp(colBox, self,'vEdgePanFac', text="Zoom factor")
        LyAddHandSplitProp(colBox, self,'vEdgePanSpeed', text="Speed")
        if (self.dsIncludeDev)or(self.vIsOverwriteZoomLimits):
            LyAddHandSplitProp(colBox, self,'vIsOverwriteZoomLimits', active=self.vIsOverwriteZoomLimits)
            if self.vIsOverwriteZoomLimits:
                LyAddHandSplitProp(colBox, self,'vOwZoomMin')
                LyAddHandSplitProp(colBox, self,'vOwZoomMax')
        ##
        for cls in dict_vtClasses:
            if cls.canDrawInAppearance:
                cls.LyDrawInAppearance(colMain, self)
    def LyDrawTabDraw(self, where):
        def LyAddPairProp(where, txt):
            row = where.row(align=True)
            row.prop(self, txt)
            row.active = getattr(self, txt.replace("Colored","Draw"))
        colMain = where.column()
        splDrawColor = colMain.box().split(align=True)
        splDrawColor.use_property_split = True
        colDraw = splDrawColor.column(align=True, heading='Draw')
        colDraw.prop(self,'dsIsDrawText')
        colDraw.prop(self,'dsIsDrawMarker')
        colDraw.prop(self,'dsIsDrawPoint')
        colDraw.prop(self,'dsIsDrawLine')
        colDraw.prop(self,'dsIsDrawSkArea')
        with LyAddQuickInactiveCol(colDraw, active=self.dsIsDrawText) as row:
            row.prop(self,'dsIsDrawNodeNameLabel', text="Node text") #"Text for node"
        colCol = splDrawColor.column(align=True, heading='Colored')
        LyAddPairProp(colCol,'dsIsColoredText')
        LyAddPairProp(colCol,'dsIsColoredMarker')
        LyAddPairProp(colCol,'dsIsColoredPoint')
        LyAddPairProp(colCol,'dsIsColoredLine')
        LyAddPairProp(colCol,'dsIsColoredSkArea')
        tgl = (self.dsIsDrawLine)or(self.dsIsDrawPoint)or(self.dsIsDrawText and self.dsIsDrawNodeNameLabel)
        with LyAddQuickInactiveCol(colCol, active=tgl) as row:
            row.prop(self,'dsIsColoredNodes')
        ##
        colBox = LyAddLabeledBoxCol(colMain, text="Special")
        #LyAddHandSplitProp(colBox, self,'dsIsDrawNodeNameLabel', active=self.dsIsDrawText)
        LyAddHandSplitProp(colBox, self,'dsIsAlwaysLine')
        LyAddHandSplitProp(colBox, self,'dsIsSlideOnNodes')
        ##
        colBox = LyAddLabeledBoxCol(colMain, text="Colors")
        LyAddHandSplitProp(colBox, self,'dsSocketAreaAlpha', active=self.dsIsDrawSkArea)
        tgl = ( (self.dsIsDrawText   and not self.dsIsColoredText  )or
                (self.dsIsDrawMarker and not self.dsIsColoredMarker)or
                (self.dsIsDrawPoint  and not self.dsIsColoredPoint )or
                (self.dsIsDrawLine   and not self.dsIsColoredLine  )or
                (self.dsIsDrawSkArea and not self.dsIsColoredSkArea) )
        LyAddHandSplitProp(colBox, self,'dsUniformColor', active=tgl)
        tgl = ( (self.dsIsDrawText   and self.dsIsColoredText  )or
                (self.dsIsDrawPoint  and self.dsIsColoredPoint )or
                (self.dsIsDrawLine   and self.dsIsColoredLine  ) )
        LyAddHandSplitProp(colBox, self,'dsUniformNodeColor', active=(tgl)and(not self.dsIsColoredNodes))
        tgl1 = (self.dsIsDrawPoint and self.dsIsColoredPoint)
        tgl2 = (self.dsIsDrawLine  and self.dsIsColoredLine)and(not not self.dsCursorColorAvailability)
        LyAddHandSplitProp(colBox, self,'dsCursorColor', active=tgl1 or tgl2)
        LyAddHandSplitProp(colBox, self,'dsCursorColorAvailability', active=self.dsIsDrawLine and self.dsIsColoredLine)
        ##
        colBox = LyAddLabeledBoxCol(colMain, text="Customization")
        LyAddHandSplitProp(colBox, self,'dsDisplayStyle')
        LyAddHandSplitProp(colBox, self,'dsFontFile')
        if not self.dsFontFile.endswith((".ttf",".otf")):
            spl = colBox.split(factor=0.4, align=True)
            spl.label(text="")
            spl.label(text=txt_onlyFontFormat, icon='ERROR')
        LyAddThinSep(colBox, 0.5)
        LyAddHandSplitProp(colBox, self,'dsLineWidth')
        LyAddHandSplitProp(colBox, self,'dsPointScale')
        LyAddHandSplitProp(colBox, self,'dsFontSize')
        LyAddHandSplitProp(colBox, self,'dsMarkerStyle')
        ##
        colBox = LyAddLabeledBoxCol(colMain, text="Advanced")
        LyAddHandSplitProp(colBox, self,'dsManualAdjustment')
        LyAddHandSplitProp(colBox, self,'dsPointOffsetX')
        LyAddHandSplitProp(colBox, self,'dsFrameOffset')
        LyAddHandSplitProp(colBox, self,'dsDistFromCursor')
        LyAddThinSep(colBox, 0.25) #Gaps between checkboxes add up, so extra spacing is needed for alignment.
        LyAddHandSplitProp(colBox, self,'dsIsAllowTextShadow')
        colShadow = colBox.column(align=True)
        LyAddHandSplitProp(colShadow, self,'dsShadowCol', active=self.dsIsAllowTextShadow)
        LyAddHandSplitProp(colShadow, self,'dsShadowBlur') #Shadow blur separates them so they don't merge in the middle.
        row = LyAddHandSplitProp(colShadow, self,'dsShadowOffset', returnAsLy=True).row(align=True)
        row.row().prop(self,'dsShadowOffset', text="X  ", translate=False, index=0, icon_only=True)
        row.row().prop(self,'dsShadowOffset', text="Y  ", translate=False, index=1, icon_only=True)
        colShadow.active = self.dsIsAllowTextShadow
        ##
        colDev = colMain.column(align=True)
        if (self.dsIncludeDev)or(self.dsIsFieldDebug)or(self.dsIsTestDrawing):
            with LyAddQuickInactiveCol(colDev, active=self.dsIsFieldDebug) as row:
                row.prop(self,'dsIsFieldDebug')
            with LyAddQuickInactiveCol(colDev, active=self.dsIsTestDrawing) as row:
                row.prop(self,'dsIsTestDrawing')
    def LyDrawTabKeymaps(self, where):
        colMain = where.column()
        colMain.separator()
        rowLabelMain = colMain.row(align=True)
        rowLabel = rowLabelMain.row(align=True)
        rowLabel.alignment = 'CENTER'
        rowLabel.label(icon='DOT')
        rowLabel.label(text="Node Editor")
        rowLabelPost = rowLabelMain.row(align=True)
        colList = colMain.column(align=True)
        kmUNe = GetUserKmNe()
        ##
        kmiCats = KmiCats()
        kmiCats.cus = KmiCat('vaKmiCustomDiscl',     set())
        kmiCats.qqm = KmiCat('vaKmiQqmDiscl',        set(), dict_setKmiCats['qqm'] )
        kmiCats.grt = KmiCat('vaKmiMainstreamDiscl', set(), dict_setKmiCats['grt'] )
        kmiCats.oth = KmiCat('vaKmiOtjersDiscl',     set(), dict_setKmiCats['oth'] )
        kmiCats.spc = KmiCat('vaKmiSpecialDiscl',    set(), dict_setKmiCats['spc'] )
        kmiCats.cus.LCond = lambda a: a.id<0 #Negative id for custom ones? Fine; use it as the identifying criterion.
        kmiCats.qqm.LCond = lambda a: any(True for txt in {'quickOprFloat','quickOprVector','quickOprBool','quickOprColor','justPieCall','isRepeatLastOperation'} if getattr(a.properties, txt, None))
        kmiCats.grt.LCond = lambda a: a.idname in kmiCats.grt.set_idn
        kmiCats.oth.LCond = lambda a: a.idname in kmiCats.oth.set_idn
        kmiCats.spc.LCond = lambda a:True
        #In older addon versions with a different search method, the "keymap" tab displayed items in reverse registration order of kmidef calls with the same `cls`.
        #Now it is done this way. How the previous method worked is unknown.
        scoAll = 0
        for li in kmUNe.keymap_items:
            if li.idname.startswith("node.voronoi_"):
                for dv in kmiCats.__dict__.values():
                    if dv.LCond(li):
                        dv.set_kmis.add(li)
                        dv.sco += 1
                        break
                scoAll += 1 #There are now so many hotkeys that knowing their count is useful.
        if kmUNe.is_user_modified:
            rowRestore = rowLabelMain.row(align=True)
            with LyAddQuickInactiveCol(rowRestore, align=False) as row:
                row.prop(self,'vaInfoRestore', text="", icon='INFO', emboss=False)
            rowRestore.context_pointer_set('keymap', kmUNe)
            rowRestore.operator('preferences.keymap_restore', text="Restore")
        else:
            rowLabelMain.label()
        rowAddNew = rowLabelMain.row(align=True)
        rowAddNew.ui_units_x = 12
        rowAddNew.separator()
        rowAddNew.operator(VoronoiOpAddonTabs.bl_idname, text="Add New", icon='NONE').opt = 'AddNewKmi' #NONE  ADD
        def LyAddKmisCategory(where, cat):
            if not cat.set_kmis:
                return
            colListCat = where.row().column(align=True)
            txt = self.bl_rna.properties[cat.propName].name
            if not LyAddDisclosureProp(colListCat, self, cat.propName, txt=TranslateIface(txt)+f" ({cat.sco})", active=False, isWide=1-1):
                return
            for li in sorted(cat.set_kmis, key=lambda a:a.id):
                colListCat.context_pointer_set('keymap', kmUNe)
                rna_keymap_ui.draw_kmi([], bpy.context.window_manager.keyconfigs.user, kmUNe, li, colListCat, 0) #Note: if colListCat is not colListCat, kmi removal becomes unavailable.
        LyAddKmisCategory(colList, kmiCats.cus)
        LyAddKmisCategory(colList, kmiCats.grt)
        LyAddKmisCategory(colList, kmiCats.oth)
        LyAddKmisCategory(colList, kmiCats.spc)
        LyAddKmisCategory(colList, kmiCats.qqm)
        rowLabelPost.label(text=f"({scoAll})", translate=False)

    def LyDrawTabInfo(self, where):
        def LyAddUrlHl(where, text, url, txtHl=""):
            row = where.row(align=True)
            row.alignment = 'LEFT'
            if txtHl:
                txtHl = "#:~:text="+txtHl
            row.operator('wm.url_open', text=text, icon='URL').url=url+txtHl
            row.label()
        colMain = where.column()
        with LyAddQuickInactiveCol(colMain, att='column') as row:
            row.alignment = 'LEFT'
            row.label(text=txt_addonVerDateCreated)
        colUrls = colMain.column()
        LyAddUrlHl(colUrls, "Check for updates yourself", "https://github.com/ugorek000/VoronoiLinker", txtHl="Latest%20version")
        colUrls.separator()
        row = colMain.row(align=True)
        row.alignment = 'LEFT'
        row.operator(VoronoiOpAddonTabs.bl_idname, text=txt_copySettAsPyScript, icon='COPYDOWN').opt = 'GetPySett' #SCRIPT  COPYDOWN
        ##
        colVlTools = colMain.column(align=True)
        ##
        colLangDebug = colMain.column(align=True)
        if (self.dsIncludeDev)or(self.vaLangDebDiscl):
            with LyAddQuickInactiveCol(colLangDebug, active=self.vaLangDebDiscl) as row:
                row.prop(self,'vaLangDebDiscl')
        if self.vaLangDebDiscl:
            row = colLangDebug.row(align=True)
            row.alignment = 'LEFT'
            row.label(text=f"[{langCode}]", translate=False)
            row.label(text="–", translate=False)
            if langCode in dict_vlHhTranslations:
                dict_copy = dict_vlHhTranslations[langCode].copy()
                del dict_copy['trans']
                row.label(text=repr(dict_copy), translate=False)
            else:
                with LyAddQuickInactiveCol(row) as row:
                    row.label(text="{}", translate=False)
            colLangDebug.row().prop(self,'vaLangDebEnum', expand=True)
            def LyAddAlertNested(where, text):
                with LyAddQuickInactiveCol(where) as row:
                    row.label(text=text, translate=False)
                row = where.row(align=True)
                row.label(icon='BLANK1')
                return row.column(align=True)
            def LyAddTran(where, label, text, *, dot="."):
                rowRoot = where.row(align=True)
                with LyAddQuickInactiveCol(rowRoot) as row:
                    row.alignment = 'LEFT'
                    row.label(text=label+": ", translate=False)
                row = rowRoot.row(align=True)
                col = row.column(align=True)
                text = TranslateIface(text)
                if text:
                    list_split = text.split("\n")
                    hig = length(list_split)-1
                    for cyc, li in enumerate(list_split):
                        col.label(text=li+(dot if cyc==hig else ""), translate=False)
            def LyAddTranDataForProp(where, pr, dot="."):
                colRoot = where.column(align=True)
                with LyAddQuickInactiveCol(colRoot) as row:
                    row.label(text=pr.identifier, translate=False)
                row = colRoot.row(align=True)
                row.label(icon='BLANK1')
                col2 = row.column(align=True)
                LyAddTran(col2, "Name", pr.name, dot="")
                if pr.description:
                    LyAddTran(col2, "Description", pr.description, dot=dot)
                if type(pr)==typeEnum:
                    for en in pr.enum_items:
                        LyAddTranDataForProp(col2, en, dot="")
            typeEnum = bpy.types.EnumProperty
            match self.vaLangDebEnum:
                case 'FREE':
                    txt = TranslateIface("Free")
                    col = LyAddAlertNested(colLangDebug, f"{txt}")
                    col.label(text="Virtual")
                    col.label(text="Colored")
                    col.label(text="Restore")
                    col.label(text="Add New")
                    col.label(text="Edge pan")
                    with LyAddQuickInactiveCol(col, att='column') as col0:
                        col0.label(text="Zoom factor")
                        col0.label(text="Speed")
                    col.label(text="Pie")
                    col.label(text="Box ")
                    col.label(text="Special")
                    col.label(text="Colors")
                    col.label(text="Customization")
                    col.label(text="Advanced")
                    col.label(text=txt_FloatQuickMath)
                    col.label(text=txt_VectorQuickMath)
                    col.label(text=txt_BooleanQuickMath)
                    col.label(text=txt_ColorQuickMode)
                    col.label(text=txt_vmtNoMixingOptions)
                    col.label(text=txt_vqmtThereIsNothing)
                    col.label(text=bl_info['description'])
                    col.label(text=txt_addonVerDateCreated)

                    col.label(text=txt_onlyFontFormat)
                    col.label(text=txt_copySettAsPyScript)
                    col.label(text=txt_сheckForUpdatesYourself)
                case 'SPECIAL':
                    txt = TranslateIface("Special")
                    col0 = LyAddAlertNested(colLangDebug, f"[{txt}]")
                    col1 = LyAddAlertNested(col0, "VMT")
                    for dv in dict_vmtMixerNodesDefs.values():
                        col1.label(text=dv[2])
                    col1 = LyAddAlertNested(col0, "VQMT")
                    for di in dict_vqmtQuickMathMain.items():
                        col2 = LyAddAlertNested(col1, di[0])
                        for ti in di[1]:
                            if ti[0]:
                                col2.label(text=ti[0])
                case 'ADDONPREFS':
                    col = LyAddAlertNested(colLangDebug, "[AddonPrefs]")
                    set_toolBoxDisctPropNames = set([cls.disclBoxPropName for cls in dict_vtClasses])|set([cls.disclBoxPropNameInfo for cls in dict_vtClasses])
                    set_toolBoxDisctPropNames.update({'vaLangDebEnum'})
                    for pr in self.bl_rna.properties[2:]:
                        if pr.identifier not in set_toolBoxDisctPropNames:
                            LyAddTranDataForProp(col, pr)
                case _:
                    dict_toolBlabToCls = {cls.bl_label.upper():cls for cls in dict_vtClasses}
                    set_alreadyDone = set() #Already useless given the split with vaLangDebEnum.
                    col0 = colLangDebug.column(align=True)
                    cls = dict_toolBlabToCls[self.vaLangDebEnum]
                    col1 = LyAddAlertNested(col0, cls.bl_label)
                    rna = eval(f"bpy.ops.{cls.bl_idname}.get_rna_type()") #For some reason `getattr(bpy.ops, cls.bl_idname).get_rna_type()` doesn't work via getattr.
                    for pr in rna.properties[1:]: #Skip rna_type.
                        rowLabel = col1.row(align=True)
                        if pr.identifier not in set_alreadyDone:
                            LyAddTranDataForProp(rowLabel, pr)
                            set_alreadyDone.add(pr.identifier)
class VoronoiAddonPrefs(VoronoiAddonPrefs):
    def draw(self, context):
        def LyAddDecorLyColRaw(where, sy=0.05, sx=1.0, en=False):
            where.prop(self,'vaDecorLy', text="")
            where.scale_x = sx
            where.scale_y = sy #If less than 0.05, the layout disappears and the angularity is lost.
            where.enabled = en
        colLy = self.layout.column()
        colMain = colLy.column(align=True)
        colTabs = colMain.column(align=True)
        rowTabs = colTabs.row(align=True)
        #Tab switching is done via an operator to avoid accidentally switching tabs while dragging with the mouse held, which is tempting with so many "isColored" items.
        #They are also decorated more like "tabs", which a regular prop layout with 'expand=True' can't do.
        for cyc, li in enumerate(en for en in self.rna_type.properties['vaUiTabs'].enum_items):
            col = rowTabs.row().column(align=True)
            col.operator(VoronoiOpAddonTabs.bl_idname, text=TranslateIface(li.name), depress=self.vaUiTabs==li.identifier).opt = li.identifier
            #Looks even more like tabs
            LyAddDecorLyColRaw(col.row(align=True)) #row.operator(VoronoiOpAddonTabs.bl_idname, text="", emboss=False) #Works via an operator too.
            #col.scale_x = min(1.0, (5.5-cyc)/2)
        colBox = colTabs.column(align=True)
        #LyAddDecorLyColRaw(colBox.row(align=True))
        #LyAddDecorLyColRaw(colBox.row(align=True), sy=0.25) #The box can't be narrower than its empty state, so another way had to be found..
        try:
            match self.vaUiTabs:
                case 'SETTINGS':
                    self.LyDrawTabSettings(colMain)
                case 'APPEARANCE':
                    self.LyDrawTabAppearance(colMain)
                case 'DRAW':
                    self.LyDrawTabDraw(colMain)
                case 'KEYMAP':
                    self.LyDrawTabKeymaps(colMain)
                case 'INFO':
                    self.LyDrawTabInfo(colMain)
        except Exception as ex:
            LyAddEtb(colMain) #colMain.label(text=str(ex), icon='ERROR', translate=False)

dict_classes[VoronoiOpAddonTabs] = True
dict_classes[VoronoiAddonPrefs] = True

list_addonKeymaps = []

isRegisterFromMain = False

def register():
    for dk in dict_classes:
        bpy.utils.register_class(dk)

    # Initialize preferences
    prefs = Prefs()
    if isRegisterFromMain:
        if hasattr(bpy.types.SpaceNodeEditor, 'handle'):
            bpy.types.SpaceNodeEditor.nsReg = perf_counter_ns()
    else:
        prefs.vlnstLastExecError = ""
        prefs.vaLangDebDiscl = False
        for cls in dict_vtClasses:
            setattr(prefs, cls.disclBoxPropNameInfo, False)
        prefs.dsIsTestDrawing = False

    # Register keymap items
    kmANe = bpy.context.window_manager.keyconfigs.addon.keymaps.new(name="Node Editor", space_type='NODE_EDITOR')
    for blid, key, shift, ctrl, alt, repeat, dict_props in list_kmiDefs:
        kmi = kmANe.keymap_items.new(idname=blid, type=key, value='PRESS', shift=shift, ctrl=ctrl, alt=alt, repeat=repeat)
        kmi.active = blid != 'node.voronoi_dummy'
        if dict_props:
            for dk, dv in dict_props.items():
                setattr(kmi.properties, dk, dv)
        list_addonKeymaps.append(kmi)

    # Register node connection logic (soldering system)
    RegisterSolderings()

def unregister():
    # Unregister soldering logic
    UnregisterSolderings()

    # Remove keymap items
    kmANe = bpy.context.window_manager.keyconfigs.addon.keymaps["Node Editor"]
    for li in list_addonKeymaps:
        kmANe.keymap_items.remove(li)
    list_addonKeymaps.clear()

    # Unregister Blender classes
    for dk in dict_classes:
        bpy.utils.unregister_class(dk)

# For repeated script runs, disables existing keymaps to avoid duplicates.
def DisableKmis():
    kmUNe = GetUserKmNe()
    for li, *oi in list_kmiDefs:
        for kmiCon in kmUNe.keymap_items:
            if li == kmiCon.idname:
                kmiCon.active = False  # Deactivate duplicates
                kmiCon.active = True   # Reactivate original

if __name__ == "__main__":
    DisableKmis()
    isRegisterFromMain = True
    register()
