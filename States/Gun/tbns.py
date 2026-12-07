import pygame,os,re,math,random,string
import json
from pygame.math import Vector2
from pynaccle.statemachine import State
from pynaccle.objectsystem import objectManager
import sys

# tbns; time before next shot
class Tbns(State):

    def __init__(self):
        State.__init__(self)

    def enter(self):

        if self.parent_node.select_fire in ['semiauto','pumpaction']:
            self.parent_node.shooting_timer.timer_complete = False
            self.parent_node.is_shooting = False

    def update(self):
        
        # update raycast
        self.parent_node.visualise_raycast()

        # submit event processing
        self.submit_event_processing()

        # run timer
        self.run_timer()

        # move to idle after racking
        if self.timer_complete:
            self.emit("IDLE")

        # if not self.parent_node.bullets_remaining_in_mag and self.parent_node.select_fire == 'fullauto' and self.parent_node.is_shooting:

        #     self.emit("RELOADING")

    def completed(self):

        self.timer_init()
        self.done = False
        self.next_state = None
        

    def handle_event(self, event):

        # handling mouse clicks
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:

                # if not dual wield or alternating click and dual wield
                if not self.parent_node.is_dual_wield:

                    if (self.parent_node.bullets_remaining_in_mag < self.parent_node.magazine_size):

                        self.emit('RELOADING')
                            
       
        # handling mouse clicks
        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == pygame.BUTTON_LEFT:

                # do a quick check if there the whole magazine size has been fired, if it has then force a reload
                if (self.parent_node.total_ammo_stock > 0 and self.parent_node.bullets_remaining_in_mag == 0): # here bullets being 0 means that all has been fired
                        
                    # if we do have ammo then reload
                    self.emit("RELOADING")


        # handling mouse clicks
        elif event.type == pygame.MOUSEBUTTONUP:

            if event.button == pygame.BUTTON_LEFT:

                self.parent_node.is_shooting = False


            
        