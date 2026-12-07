import pygame,os,re,sys
from pygame.math import Vector2
from gun import Gun
from pynaccle.statemachine import StateMachine
from States.Player.idle import Idle
from States.Player.walking import Walking
from States.Player.running import Running
from States.Player.throwinganimation import ThrowingAnimation
from States.Player.throwitem import ThrowItem
from pynaccle.moveableobject import Moveable_Object
from pynaccle.utils import *
from pynaccle.screen import gameScreen
from pynaccle.inventory import Inventory
from pynaccle.objectsystem import objectManager
from pynaccle.configs import configData
from pynaccle.reticle import Reticle
import numpy as np
from pyglm import glm


pygame.font.init()

## USEFUL INFO
# self.current weapon is actual weapon object
# self.current_wepaon_slot is the key used to access the weapon object in the weapon slot dictionary
# self.left_hand_weapon_slots is a dictioanry with the weapon number as key and the weapon object object as a value
# self.left_hand_weapon_slots[self.weapon_choice] returns weapon object if the slot is filled

class Player(Moveable_Object,StateMachine):

    def __init__(self):

        Moveable_Object.__init__(self)

        # movement
        self.movementx = [0,0] # index 0 is no movememnt, -1 left, 1 right
        self.movementy = [0,0] # index 0 is no movement, -1 up, 1 down

        self.mouse_pos = (0,0)
        
        # get reticle 
        self.reticle = Reticle()
        self.reticleChoice = None

        # create inventory obj
        self.inventory = Inventory()

        # starting weapon
        self.starting_weapon = 'Pistol'

        # store cache of all weapons we have used
        self.cachedWeapons = {}

        # total number of weapons player can carry
        self.weaponCarryLimit = 2
        
        # total number of distraction objects
        self.distractionItemCarryLimit = 3

        # list of items
        self.picked_items = []

        # collected buildable parts
        self.collectedParts = {}

        # slide variable
        self.slide_friction = 3

        # store enemies killed this frame
        self.killedThisFrame = []
        
        # target position for shooting
        self.shooting_target_position = (0,0)

        # give starting weapon, added to inventory in give wepaon function
        self.weapon = None
        self.inventory.inventory['weapons'] = []
        give_weapon(gameobj=self,weaponName=self.starting_weapon,weaponClass=Gun,weaponParams=configData.loadedConfigs['gun'])
        
        # remove after testing
        self.inventory.add_item(k1='L2ItemSlot',v=objectManager.inactive_pool['Distraction'][0])
        
        objectManager.inactive_pool['Distraction'].remove(objectManager.inactive_pool['Distraction'][0])
    



    # function to link set attirbutes, init and storing original values on obj start
    def start(self,attributes:dict):

        set_attributes(game_object=self,attributes=attributes)
        self.init()
        store_original_vars(game_object=self)

    # reinit
    def init(self):

        # update raycast vars
        self.weapon.wielded_by = self

        self.states = {'IDLE':Idle(),
                       'WALKING':Walking(),
                       'RUNNING':Running(),
                       'THROWINGANIMATION':ThrowingAnimation(),
                       'THROWITEM':ThrowItem()
                       }
        
        # set parent node for player states
        for x in self.states:
            self.states[x].parent_node = self
        
        self.state = self.states['IDLE']
        
        self.add_movement_vector(unique_id='movement',direction_vectorX=0,direction_vectorY=0,acceleration=5,
                                            acceleration_rate=0,acceleration_rate_change='negative',max_value=0,
                                            invert_direction_vectors_on_collision=False,delete_on_max_value=False)
        
        self.states['RUNNING'].timer_speed = 0.1
        
        # init reticle
        self.reticle.parentNode = self
        self.reticle.init()
        
        super().init()

        
    # function to check if player can throw something
    @property
    def canThrow(self):
        
        if self.inventory.inventory['L2ItemSlot']:
            return True
        return False
    
    # handle collision damage etc
    def handle_collision(self,game_object:object,axis:str):

        # if inactive dont bother running code        
        if not self.is_active:
            return

        if game_object.object_of_origin == 'Game':

            # if game_object.__class__.__name__ in ['Wall','Door']:
            if array_is_in_array(get_mro(gameObject=game_object),['Wall','Interactable']):

                if axis == 'x':
                    if self.movement[0] < 0:
                        self.hurtbox.left = game_object.hurtbox.right

                    elif self.movement[0] > 0:
                        self.hurtbox.right = game_object.hurtbox.left

                elif axis == 'y':
                    if self.movement[1] < 0:
                        self.hurtbox.top = game_object.hurtbox.bottom

                    if self.movement[1] > 0:
                        self.hurtbox.bottom = game_object.hurtbox.top

    # apply a slow down effect to movement if no keys are being pressed
    def slide_after_stop(self):

        # player is not moving
        if sum(self.movementx) == 0 and sum(self.movementy) == 0:

            if 'movement' in self.movement_vectors:

                # by using this method we use whatever velocity existed before and move that way
                self.movement_vectors['movement']['acceleration_rate'] = 3
                

        # player is moving
        else:

            if 'movement' in self.movement_vectors:

                self.movement_vectors['movement']['direction_vectorX'] = sum(self.movementx)
                self.movement_vectors['movement']['direction_vectorY'] = sum(self.movementy)
                self.movement_vectors['movement']['acceleration_rate'] = 0
                self.movement_vectors['movement']['acceleration'] = 1

    # update movement vectors each frame
    def update_direction_vector(self):

        self.movement_vectors['movement']['direction_vectorX'] = sum(self.movementx)
        self.movement_vectors['movement']['direction_vectorY'] = sum(self.movementy)

    # update shooting target position
    def update_shooting_target_position(self):
        
        self.shooting_target_position = (self.reticle.gameworldMousePos)
        self.weapon.shooting_start_position = self.hurtbox.center

    def swap_weapon(self):

        swap_weapon(self)
        
    def use_throwable(self):
        # init obj to to be thrown so it getsa thrown immediately
        # get obj
        objToThrow = self.inventory.inventory['L2ItemSlot'][0]
        
        # init obj
        objToThrow.init()
        
        # setting start and target pos
        objToThrow.start_position = self.hurtbox.center
        objToThrow.hurtbox.center = self.hurtbox.center
        objToThrow.target_position = self.shooting_target_position

        objToThrow.length_to_target = (Vector2(objToThrow.target_position) - Vector2(objToThrow.hurtbox.center)).length()

        # set bullet direction/current angle
        direction_vectorX, direction_vectorY = Vector2(objToThrow.target_position) - Vector2(objToThrow.start_position)

        # update movement vector
        objToThrow.add_movement_vector(unique_id='movement',direction_vectorX=direction_vectorX,direction_vectorY=direction_vectorY,
                                                    acceleration=objToThrow.acceleration,max_value=0,acceleration_rate_change='negative',
                                                    delete_on_max_value=True)
        # find current angle
        objToThrow.currentAngle = (direction_vectorX,direction_vectorY,0)
        
        objToThrow.is_active = True
        
        objToThrow.pathing = 'regular'
        
        self.inventory.inventory['L2ItemSlot'].remove(objToThrow)

        # objToThrow.state = objToThrow.states['THROWN']
        objectManager.add_game_object_to_active_pool(objToThrow)

        
    # function deplete/increase stamina
    def update_stamina(self):

        if self.state.__class__.__name__ != 'Running':
            self.stamina += configData.loadedConfigs['params']['gameDelta']/2

        if self.state.__class__.__name__ == 'Running':
            self.stamina -= configData.loadedConfigs['params']['gameDelta']
            
        self.stamina = np.clip(self.stamina,0,self.original_vars['stamina'])
        
    def find_closest_interactable(self):
        
        # get all nearby interavtables
        interactables = [x for x in self.surroundingGameObjects if array_is_in_array(get_mro(gameObject=x),['Interactable'])]

        # if interactables find the closest one
        if interactables:
            closestInteractable = min(interactables,key=lambda x:find_dist_between_points(x.hurtbox.center,self.hurtbox.center))
            closestInteractable.interactingObj = self
    
    def update(self):
        
        # reset killed 
        self.killedThisFrame = []
        
        if self.state.done:
            self.transition_to_next_state()

        self.state.update()

        # update position
        self.update_position()
        
        # update reticle
        self.reticle.update()
    
        # self.draw_surface(position=self.hurtbox.center)
        

# reticle sprite becomes mouse sprite
# there are two positions, one is the reticle position, and the other is the mouse position
# the mouse position always tries to reach the reticle position
# when you shoot, the reticle position is moved if the weapon has high reticle kickback
# so the mouse pos will try to move towards it
# when recoil is applied, we move the mouse pos, then ther
    
