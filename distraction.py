import pygame,json
from pygame.math import Vector2
from pynaccle.enemy import Enemy
from pynaccle.moveableobject import Moveable_Object
from pynaccle.utils import *
from pynaccle.objectsystem import objectManager
from pynaccle.weapon import Bullet
from pynaccle.statemachine import StateMachine
from pynaccle.configs import configData
from States.Distraction.death import Death
from States.Distraction.distracting import Distracting
from States.Distraction.thrown import Thrown


# from ItemBench import ItemPools,ItemPoolsReset,remove_from_itempool,add_to_itempool
pygame.font.init()

class Distraction(StateMachine,Bullet):

    def __init__(self):
        
        super().__init__()
        
        self.states = {'THROWN':Thrown(),
                       'DISTRACTING':Distracting(),
                       'DEATH':Death()}
        
        # set parent node for player states
        for x in self.states:
            self.states[x].parent_node = self
        
        self.state = self.states['THROWN']
        
    def init(self):

        set_attributes(game_object=self,attributes=configData.loadedConfigs['throwable'][self.__class__.__name__])

        store_original_vars(game_object=self)
        
        super().init()
        

    # set handle colliison to be state dependent

    
    # handle collision damage etc
    def handle_collision(self,game_object:object,axis:str):
        self.state.handle_collision(game_object,axis)
        
        
            
    # apply damage function, handles death too
    def apply_damage(self,gameobj:Moveable_Object,damage:float):
        self.state.apply_damage(gameobj,damage)
