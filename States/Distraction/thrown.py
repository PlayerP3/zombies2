import pygame,os,re,math,random,string,sys
import json
from pygame.math import Vector2
from pynaccle.statemachine import State
from pynaccle.objectsystem import objectManager
from pynaccle.utils import *

class Thrown(State):

    def __init__(self):

        State.__init__(self)

    def enter(self):

        pass

    def update(self):

        # submit event processing
        self.submit_event_processing()
        
        # movement
        self.parent_node.move_and_collide()
        
        # draw surface
        self.parent_node.submit_to_render()
        
        # update position
        self.parent_node.update_position()
        
        # the state end condition    
        if not self.parent_node.movement_vectors:
            self.emit('DISTRACTING')                   
        
        if self.parent_node.movement_vectors: 
            # update current angle
            self.parent_node.currentAngle = (self.parent_node.movement_vectors['movement']["direction_vectorX"],self.parent_node.movement_vectors['movement']["direction_vectorY"],0)
            
            
    # apply damage function, handles death too
    def apply_damage(self,gameobj,damage):
        
        pass
    
    # handle collision damage etc
    def handle_collision(self,game_object:object,axis:str):
                
        if not self.parent_node.is_active or not game_object.is_active:
            return

        # FOR PLAYER BULLETS
        if self.parent_node.object_of_origin == 'Player':

            if game_object.object_of_origin == 'Game':
            
                if game_object.__class__.__name__ == 'Wall':
                    
                    if axis == 'x':
                        if self.parent_node.movement[0] < 0:
                            self.parent_node.hurtbox.left = game_object.hurtbox.right

                        elif self.parent_node.movement[0] > 0:
                            self.parent_node.hurtbox.right = game_object.hurtbox.left
                            
                        self.parent_node.movement_vectors['movement']['inversion_collisionX'] = True

                    elif axis == 'y':
                        if self.parent_node.movement[1] < 0:
                            self.parent_node.hurtbox.top = game_object.hurtbox.bottom

                        if self.parent_node.movement[1] > 0:
                            self.parent_node.hurtbox.bottom = game_object.hurtbox.top
                            
                        self.parent_node.movement_vectors['movement']['inversion_collisionY'] = True

            if game_object.object_of_origin == 'Player':
                return
