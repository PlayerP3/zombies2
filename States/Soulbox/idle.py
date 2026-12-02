#import pygame,os,re,math,random,string,sys
import json
from pynaccle.objectsystem import objectManager
from pygame.math import Vector2
from pynaccle.statemachine import State
from pynaccle.configs import configData
from pynaccle.utils import *


class Idle(State):

    def __init__(self):

        State.__init__(self)

    def enter(self):

        # clear any interacting objs
        self.parent_node.clear_interactingObj()

        # set new time limit
        # self.parent_node.interactTimer.timer_limit = self.parent_node.stateInteractTimeLimit[self.__class__.__name__.upper()]

    def update(self):

        # run move and collide, end condition is in here
        self.parent_node.move_and_collide()  

        # draw surface
        self.parent_node.submit_to_render()
        
        # update pos
        self.parent_node.update_position()
        
        # process enemies dying within range of the soulbox
        self.create_soul_on_enemy_death()

        # run end contiion
        self.end_condition()


    # collision check
    def collision_check(self,axis:str='y'):

        # find surrounding objects
          

        # go through all possible game objects
        for game_object in self.parent_node.surroundingGameObjects:

            # skip collision if game object exists already
            if game_object in self.parent_node.nearbyObjs:
                continue

            # check for collision and handle
            collision,hitbox = self.parent_node.hitbox_collision(game_object=game_object)

            if collision:

                self.handle_collision(game_object=game_object,axis=axis)
                
    # handle collision once the check is confirmed
    def handle_collision(self,game_object:object,axis:str):

        # if inactive dont bother running code        
        if not self.parent_node.is_active:
            return
        
        if self.parent_node.soulsCollected < self.parent_node.soulsToCollect:

            if game_object.object_of_origin == 'Enemy':

                if game_object.__class__.__name__ in ['Zombie']:

                    if game_object not in self.parent_node.nearbyObjs:

                        self.parent_node.nearbyObjs.append(game_object)


        # elif self.parent_node.soulsCollected >= self.parent_node.soulsToCollect:
                
        #     if game_object.object_of_origin == 'Player':

        #         if game_object.__class__.__name__ == 'Player':

        #             if game_object.is_interacting:
        #                 self.state.emit('INTERACTING')

        #             elif not game_object.is_interacting:
        #                 self.state.emit('IDLE')

    def create_soul_on_enemy_death(self):
    
        if self.parent_node.soulsCollected < self.parent_node.soulsToCollect:
                    
            for game_object in self.parent_node.nearbyObjs:
    
                collision,hitbox = self.parent_node.hitbox_collision(game_object=game_object)
    
                # if no collision then remove it
                if not collision:
    
                    self.parent_node.nearbyObjs.remove(game_object)
    
                    continue
                
                # if there is a collision check if the obj is still active
                elif collision:
    
                    if not game_object.is_active:
    
                        # create soul
                        soulObj = objectManager.inactive_pool['Soul'][0]
                        soulObj.attachedSoulbox = self.parent_node
    
                        # init soul
                        set_attributes(game_object=soulObj,attributes=configData.loadedConfigs['souls'][self.parent_node.name]['SoulInit'])
                        soulObj.init()
                        soulObj.spawn(pos=game_object.hurtbox.center)
                        directionVectorX,directionVectorY = find_direction_vector(game_object.hurtbox.center,self.parent_node.hurtbox.center)
                        soulObj.add_movement_vector(unique_id='movement',direction_vectorX=directionVectorX,direction_vectorY=directionVectorY,
                                                                acceleration=soulObj.acceleration,max_value=soulObj.acceleration)
                        soulObj.currentAngle = (directionVectorX,directionVectorY,0)
                        objectManager.add_game_object_to_active_pool(soulObj)
                        self.parent_node.nearbyObjs.remove(game_object)
        
    
    
                       
    
    
    
    
    
    
    # end condition
    def end_condition(self):
        
        if self.parent_node.soulsCollected >= self.parent_node.soulsToCollect:
            self.emit('FILLED')
