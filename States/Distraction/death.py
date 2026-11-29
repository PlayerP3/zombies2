import pygame,os,re,math,random,string,sys
import json
from pygame.math import Vector2
from pynaccle.statemachine import State
from pynaccle.objectsystem import objectManager
from pynaccle.utils import *

class Death(State):

    def __init__(self):

        State.__init__(self)

    def enter(self):

        pass

    def update(self):
        
        self.run_timer()
        
        # draw surface
        self.parent_node.submit_to_render()
        
        # update position
        self.parent_node.update_position()
        
        if self.timer_complete:
                
            # explode
            self.parent_node.move_and_collide()
            self.parent_node.is_active = False
            self.emit('THROWN')                    
        
                                
    # apply damage function, handles death too
    def apply_damage(self,gameobj,damage):
        
        gameobj.health -= damage
        gameobj.health = max(0,gameobj.health)

        if gameobj.health <= 0:
            gameobj.is_active = False  
            
    # handle collision damage etc
    def handle_collision(self,game_object:object,axis:str):
                
        if not self.parent_node.is_active or not game_object.is_active:
            return

        # set damage variable by checking if there was a crit
        damage = 0
        crit = proc(self.parent_node.critical_chance)

        if crit:
            damage = self.parent_node.damage*self.parent_node.critical_multiplier

        elif not crit:
            damage = self.parent_node.damage

        # FOR PLAYER BULLETS
        if self.parent_node.object_of_origin == 'Player':

            # ENEMY OBJECT OF ORIGIN COLLISIONS
            # if projectile is colliding with smth from the enemy or self.object_of_origin == "None"
            if game_object.object_of_origin in ['Enemy','Zombie'] :


                # if it is the boss itself that has been collided with
                if game_object.__class__.__name__ in ["Enemy",'Zombie']:

                    self.apply_damage(gameobj=game_object,damage=damage)
                    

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
