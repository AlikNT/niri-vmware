"""Read cursor plane state on this VM without changing display settings."""
import ctypes as c
import os
from pathlib import Path

card = next((p.name for p in Path('/sys/class/drm').glob('card[0-9]*')
            if (p/'device/driver').resolve().name == 'vmwgfx' and '-' not in p.name), None)
if card is None:
    raise SystemExit('Устройство vmwgfx не найдено')
fd = os.open('/dev/dri/'+card, os.O_RDONLY)
lib = c.CDLL('libdrm.so.2')
uint = c.c_uint32

class Resources(c.Structure):
    _fields_ = [('count',uint), ('ids',c.POINTER(uint))]

class Plane(c.Structure):
    _fields_ = [('count',uint), ('formats',c.POINTER(uint)), ('id',uint), ('crtc',uint), ('fb',uint)]

lib.drmModeGetPlaneResources.restype = c.POINTER(Resources)
lib.drmModeGetPlane.restype = c.POINTER(Plane)
def planes():
    res = lib.drmModeGetPlaneResources(fd)
    if not res:
        raise SystemExit('Ошибка чтения DRM')
    ids = set(res.contents.ids[:res.contents.count])
    lib.drmModeFreePlaneResources(res)
    return ids

class Properties(c.Structure):
    _fields_ = [('count', uint), ('ids', c.POINTER(uint)), ('values', c.POINTER(c.c_uint64))]

class Property(c.Structure):
    _fields_ = [('id', uint), ('flags', uint), ('name', c.c_char * 32)]

lib.drmModeObjectGetProperties.restype = c.POINTER(Properties)
lib.drmModeGetProperty.restype = c.POINTER(Property)
property_names = {}

def plane_state(plane):
    props = lib.drmModeObjectGetProperties(fd, plane, uint(0xeeeeeeee))  # DRM_MODE_OBJECT_PLANE
    if not props:
        raise SystemExit('Ошибка чтения свойств слоя')
    values = {}
    try:
        for index in range(props.contents.count):
            key = props.contents.ids[index]
            if key not in property_names:
                info = lib.drmModeGetProperty(fd, key)
                if not info:
                    raise SystemExit('Ошибка чтения свойства DRM')
                property_names[key] = info.contents.name
                lib.drmModeFreeProperty(info)
            values[property_names[key]] = c.c_int32(props.contents.values[index]).value
    finally:
        lib.drmModeFreeObjectProperties(props)
    if not {b'HOTSPOT_X', b'HOTSPOT_Y'} <= values.keys():
        raise SystemExit(f'У слоя {plane} нет обоих свойств HOTSPOT')
    return values

def hotspot(plane):
    values = plane_state(plane)
    return values[b'HOTSPOT_X'], values[b'HOTSPOT_Y']


for cap in (2,3):
    if lib.drmSetClientCap(fd,cap,1):
        raise SystemExit('DRM atomic недоступен')
base = planes()
if lib.drmSetClientCap(fd,6,1):
    raise SystemExit('DRM cursor hotspot недоступен')
cursor = planes() - base
if not cursor:
    raise SystemExit('Не удалось выделить слой курсора')
for plane in cursor:
    hotspot(plane)
