
import pygame,random,json,os,sys,math

# set working dir to current game
os.chdir(os.path.dirname(__file__))

# add path to
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

import pynaccle.engine as Pyn
from States.Game.splash import Splash
from States.Game.paused import Paused
# from States.Game import gameover
from States.Game.gameplay import Gameplay
from States.Game.quit import Quit
from wallbuy import Wallbuy
from pynaccle.animatedsprite import AnimatedSprite
from pynaccle.sdf import LineSegment
from pynaccle.bgtile import BgTile
from door import Door
from pynaccle.wall import Wall
from spawnpoint import SpawnPoint
from buildable import Part,Bench
from soulbox import Soulbox,Soul
from pynaccle.chunks import Chunk
from pynaccle.roulette import Roulette
from weaponbox import Weaponbox
from distraction import Distraction
from enemy import Zombie
from gun import Bullet


# from pynaccle.utils import *

# build inactive pools


# init engine
core = Pyn.Engine()

core.init(states={'SPLASH':Splash(),'GAMEPLAY':Gameplay(),'PAUSED':Paused(),'QUIT':Quit()},
          classMappings={'Wallbuy':Wallbuy,'BgTile':BgTile,'Door':Door,'Wall':Wall,'SpawnPoint':SpawnPoint,'Bench':Bench,'Soulbox':Soulbox,'Chunk':Chunk,'Roulette':Roulette,'Weaponbox':Weaponbox},hitboxMetadataJSON='configs/config_hitboxes.json',
          configDir='configs',gameObjectClass_inactivePoolNumber={Zombie:500,Soul:200,Distraction:50,Bullet:1500}
          )

# spawn initial bg objects
for chunk in core.tilemapProcessor.openChunks:

    for gameobj in core.tilemapProcessor.chunkObj[chunk]:
        
        
        gameobj.init()
        gameobj.spawn(pos=gameobj.spawnLocation,vertice='topleft')
        
        # if gameobj.__class__.__name__ == 'Wallbuy':
        #      print('fffff',gameobj.spawnLocation,gameobj.hurtbox.topleft,gameobj.hurtbox.center,gameobj.sprite.get_size(),gameobj.hurtbox.size)

        # if chunk then dont add accessibility
        if gameobj.__class__.__name__ == 'Chunk':
            gameobj.dissolveTimer.elapsed_time = 1
            continue

        if gameobj.inaccessible:
            core.tilemapProcessor.inaccessible_tiles.append(gameobj.spawnLocation)

        elif not gameobj.inaccessible:
            core.tilemapProcessor.accessible_tiles.append(gameobj.spawnLocation)

    # core.tilemapProcessor.chunkObj[chunk] = core.tilemapProcessor.chunkObj[chunk][::-1]
    
# spawn initial game objects
for gameobj in core.objectManager.active_pool:
    gameobj.init()
    gameobj.spawn(pos=gameobj.spawnLocation,vertice='topleft')

    # if gameobj.__class__.__name__ == 'Wallbuy':
    #     print('fffff',gameobj.spawnLocation,gameobj.hurtbox.topleft,gameobj.hurtbox.center,gameobj.sprite.get_size(),gameobj.hurtbox.size)


from pynaccle.pathfinding import Pathfinding,build_astar_graph,build_true_clearance_graph
import cProfile
import pstats
import pynaccle.interactable
from player import Player
from item import Item

import pynaccle.moveableobject
from pynaccle.hud import HUD_element,HUD_Element_SDF,HeartBeatMonitor
from pynaccle.objectsystem import objectManager
import wallbuy
from pynaccle.wall import *
from roundtracker import Round_Tracker

from quest import *

# set random seed
random.seed()

# player
player = Player()
player.start(attributes=core.configData.loadedConfigs['player'])
core.objectManager.player = player
core.objectManager.player.spawn((0,0),vertice='center')

# create round manager
round_manager = Round_Tracker()
round_manager.init()

def update_health_hud(hud_element:HUD_element):

    hud_element.spriteWidthScale = (core.objectManager.player.health*hud_element.original_vars['spriteWidthScale'])/core.objectManager.player.total_health

    # gameScreen.shaderPrograms[hud_element.shader]['fillProgress'] = hud_element.spriteWidthScale

def update_health_text_hud(hud_element:HUD_element):

    # create text for current health
    text = f"{int(core.objectManager.player.health)}/{core.objectManager.player.total_health}"
    hud_element.img_path = text

def update_round_number_hud(hud_element:HUD_element):

    # create text for current health
    text = f"{round_manager.round_number}"
    hud_element.img_path = text

def update_ammo_text_hud(hud_element:HUD_element):

    # create text for current health
    text = f"{core.objectManager.player.weapon.bullets_remaining_in_mag}/{core.objectManager.player.weapon.total_ammo_stock}"
    hud_element.img_path = text

def update_points_hud(hud_element:HUD_element):

    # create text for current health
    text = f"{core.objectManager.player.money}"
    hud_element.img_path = text


def run():

    # create tile map
    # build astar graph
    build_astar_graph()
    build_true_clearance_graph()

    # create hud elements
    new_health_hud = HeartBeatMonitor()
    current_health_hud = HUD_element()
    empty_health_hud = HUD_element()
    current_health_text_hud = HUD_element()
    round_number_hud = HUD_element()
    ammo_text_hud = HUD_element()
    points_hud = HUD_element()
    splashStartHud = HUD_element()
    splashQuitHud = HUD_element()
    pauseResumeHud = HUD_element()
    pauseQuitHud = HUD_element()

    # change text hud img path
    new_health_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['NewHealthHUD'])
    current_health_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['CurrentHealthHUD'])
    empty_health_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['EmptyHealthHUD'])
    current_health_text_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['CurrentHealthTextHUD'])
    round_number_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['RoundNumberHUD'])
    ammo_text_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['AmmoTextHUD'])
    points_hud.init(attributes=core.configData.loadedConfigs['hud_elements']['PointsHUD'])
    splashStartHud.init(attributes=core.configData.loadedConfigs['hud_elements']['SplashStartHUD'])
    splashQuitHud.init(attributes=core.configData.loadedConfigs['hud_elements']['SplashQuitHUD'])
    pauseResumeHud.init(attributes=core.configData.loadedConfigs['hud_elements']['PauseResumeHUD'])
    pauseQuitHud.init(attributes=core.configData.loadedConfigs['hud_elements']['PauseQuitHUD'])

    # add any extra processing
    current_health_hud.extraProcessing.append(update_health_hud)
    current_health_text_hud.extraProcessing.append(update_health_text_hud)
    round_number_hud.extraProcessing.append(update_round_number_hud)
    ammo_text_hud.extraProcessing.append(update_ammo_text_hud)
    points_hud.extraProcessing.append(update_points_hud)
    

    # add to hud element group
    core.overlay.add_element(group='PlayerHealth',hud_element=new_health_hud)                                                                             
    core.overlay.add_element(group='PlayerHealth',hud_element=current_health_hud)
    core.overlay.add_element(group='PlayerHealth',hud_element=empty_health_hud)
    core.overlay.add_element(group='PlayerHealth',hud_element=current_health_text_hud)
    core.overlay.add_element(group='RoundNumber',hud_element=round_number_hud)
    core.overlay.add_element(group='Ammo',hud_element=ammo_text_hud)
    core.overlay.add_element(group='Points',hud_element=points_hud)
    core.overlay.add_element(group='Splash',hud_element=splashStartHud)
    core.overlay.add_element(group='Splash',hud_element=splashQuitHud)
    core.overlay.add_element(group='Pause',hud_element=pauseResumeHud)
    core.overlay.add_element(group='Pause',hud_element=pauseQuitHud)

    # connect huds to parent objects
    round_manager.connected_hud = round_number_hud
     
    # now that everything is loaded enter roun start state
    round_manager.state.enter()
    # round_manager.connected_hud = [x for x in pynaccle.hud.hud_elements['RoundNumber'] if x.name == 'RoundNumberHUD'][0]

    # add objs to active pool
    core.objectManager.add_game_object_to_active_pool(player)
    core.objectManager.add_game_object_to_active_pool(round_manager)

    # for buildable in buildable_parameters:
    for buildable in core.configData.loadedConfigs['buildable']:

        # add as key in player collected parts
        player.collectedParts[buildable] = []
        
        for bPart in core.configData.loadedConfigs['buildable'][buildable]["Parts"]:

            # init and spawn part
            gameobj = Part()

            set_attributes(game_object=gameobj,attributes=core.configData.loadedConfigs['buildable'][buildable]["Parts"][bPart])
            gameobj.init()
            gameobj.spawn(pos=gameobj.spawnLocation,vertice='topleft')

            # set buidlable object
            gameobj.buildableObject = buildable

            # add to tilemap connected chunk
            core.tilemapProcessor.chunkObj[gameobj.connectedChunk].append(gameobj)

    # if there are any work benches inject buildable data into them
    # workbenches = core.tilemapProcessor.get_obejcts(className="Bench")
    # for wb in workbenches:
    #     wb.buildableData = buildable_parameters
        
        
    # give quest to player
    myQuest = BuildItem(buildableObject='RobotBoy')
    myQuest.set_description('Build RoboBoy Wonder Weapon')
    myQuest.add_parent_nodes(nodes=objectManager.player,copyToTasks=True)   


    questManager.add_quest('Build Robotboy',myQuest)
    questManager.start_quest('Build Robotboy')
    
    # start game

    core.state.enter()
    
    # img = pygame.image.load('Sprites/Reticles/PlusReticle_16x16.png').convert_alpha() # you could also load an image
    # surf = pygame.Surface((16,16),pygame.SRCALPHA)
    # surf.blit(img,(0,0))
    # # surf.fill((120, 50, 50))        # and use that as your surface
    # color = pygame.cursors.Cursor((8, 8), surf)
    # pygame.mouse.set_cursor(color)

    # s = LineSegment()
    # s.hurtbox.center = (0,0)
    # s.init_sprite()
    # s.zoom=3
    # s.lineEndWorldPos = (0,0)
    # s.lineStartWorldPos = (32,32)
    # s.zlayer_drawing = 200
    # s.shader = 'segment_sdf'
    # quit_log = 0
    while core.playing:

        # s.submit_to_render()
        core.update()
        core.clock.tick(core.configData.loadedConfigs['params']['gameFPS'])
        # print(core.clock.get_fps())

        # quit_log += 1/60
        # if quit_log >= 10:
        #     core.playing = False

       
      
if __name__ == '__main__':

    run()
    # with cProfile.Profile() as profile:
    #     run()

    # results = pstats.Stats(profile)
    # results.sort_stats(pstats.SortKey.TIME)
    # results.print_stats()

