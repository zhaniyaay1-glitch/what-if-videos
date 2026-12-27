"""Яркость сердца в медальоне: общая для сцены и анимации."""
import bpy
from lib import A, srgb


def set_heart(ch, k):
    """k=0 — погасло, 1 — горит; можно больше 1 для вспышки"""
    q = min(max(k, 0), 1); b = bpy.data.materials[ch + '_сердце_мат'].node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*(srgb('#5C3A46') * (1 - q) + A(.45, .006, .01) * q), 1); b.inputs['Emission Strength'].default_value = .5 * max(k, 0)
    g = bpy.data.materials[ch + '_оправа_мат'].node_tree.nodes['Principled BSDF']
    g.inputs['Base Color'].default_value = (*(srgb('#8F7A5C') * (1 - q) + srgb('#E39A2E') * q), 1); g.inputs['Roughness'].default_value = .42 - .16 * q
    bpy.data.lights[ch + '_свет'].energy = 15 * max(k, 0)
    bpy.data.materials[ch + '_ореол'].node_tree.nodes['Сила'].inputs[1].default_value = 1.1 * max(k, 0)
