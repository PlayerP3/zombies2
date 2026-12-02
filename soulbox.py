from pynaccle.utils import *
import json,os
from pynaccle.moveableobject import Moveable_Object
from pynaccle.interactable import Interactable
from pynaccle.wall import Wall
import sys
from pynaccle.tilemap import tilemapProcessor
from pynaccle.objectsystem import objectManager
from pynaccle.pathfinding import *
from pynaccle.animatedsprite import AnimatedSprite
from States.Soulbox.idle import Idle
from States.Soulbox.filled import Filled

class Soul(Moveable_Object):

    def __init__(self,attachedSoulbox:object=None):

        Moveable_Object.__init__(self)
        
        self.attachedSoulbox = attachedSoulbox

    def init(self):

        super().init()

    # collision check
    def collision_check(self,axis:str='y'):
        
        # filter game objs
        filteredObjs = self.get_filtered_surrounding_objects(self.targetGameObjectTypePriorityList)

        # go through all possible game objects
        for game_object in filteredObjs:

            if game_object != self.attachedSoulbox:
                continue

            collision,hitbox = self.hitbox_collision(game_object=game_object)

            if collision:

                self.handle_collision(game_object=game_object,axis=axis)

    # handle collision once the check is confirmed
    def handle_collision(self,game_object:object,axis:str):

        # add to soul box
        self.attachedSoulbox.soulsCollected += 1

        # reset obj
        self.attachedSoulbox = None
        self.is_active = False


    # combines movement and collision function
    def update(self):

        # only show the orbital and draw it if it is active
        if self.is_active:

            # update position
            self.update_position()

            # draw surface
            # self.draw_surface(position=self.hurtbox.center)
            self.submit_to_render()

            # movement
            self.move_and_collide()


class Soulbox(Interactable):

    def __init__(self,soulsToCollect:int=6):
        
        Interactable.__init__(self)

        self.nearbyObjs = []

        self.soulsCollected = 0
        self.soulsToCollect = soulsToCollect

  
        
    def init(self):
        
        super().init()

        clear_states(self.states)
        
        # init state machine
        self.states = {'IDLE':Idle(),
                       'FILLED':Filled()}
        
        # set parent node for player states
        for x in self.states:
            self.states[x].parent_node = self
        
        self.state = self.states['IDLE']

        


    # what happens when pickup is done like changing stats etc
    def pay(self,gameobj):

        if gameobj.money >= self.cost:

            gameobj.money -= self.cost

    # collision check
    def collision_check(self,axis:str='y'):
        self.state.collision_check()
       
                
    # handle collision once the check is confirmed
    def handle_collision(self,axis:str):

        self.state.handle_collision()

        