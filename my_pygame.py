import pygame
import random
import os

from pygame.examples.music_drop_fade import draw_text_line

Width=500
Heigth=600
FPS=60
WHITE=(255,255,255)
RED=(255,0,0)
GREEN=(0,255,0)
YELLOW=(255,255,0)
BLACK=(0,0,0)

pygame.init()
pygame.mixer.init()
screen=pygame.display.set_mode((Width,Heigth))
pygame.display.set_caption("Airplane War")
clock=pygame.time.Clock()

background_image=pygame.image.load(os.path.join("img","background.png")).convert()
player_image=pygame.image.load(os.path.join("img","player.png")).convert()
mini_player_image=pygame.transform.scale(player_image,(25,20))
mini_player_image.set_colorkey(BLACK)
ammo_image=pygame.image.load(os.path.join("img","bullet.png")).convert()
rock_imgs=[]
for index in range(7):
    rock_imgs.append(pygame.image.load(os.path.join("img",f"rock{index}.png")))

expl_animation={}
expl_animation["lg"]=[]
expl_animation["sm"]=[]
expl_animation["player"]=[]
for i in range(9):
    expl_image=pygame.image.load(os.path.join("img",f"expl{i}.png")).convert()
    expl_image.set_colorkey(BLACK)
    expl_animation["lg"].append(pygame.transform.scale(expl_image,(75,75)))
    expl_animation["sm"].append(pygame.transform.scale(expl_image, (30,30)))
    player_expl_image=pygame.image.load(os.path.join("img",f"player_expl{i}.png")).convert()
    player_expl_image.set_colorkey(BLACK)
    expl_animation["player"].append(player_expl_image)

power_images={}
power_images["shield"]=pygame.image.load(os.path.join("img","shield.png")).convert()
power_images["gun"]=pygame.image.load(os.path.join("img","gun.png")).convert()

ammo_sound=pygame.mixer.Sound(os.path.join("sound","shoot.wav"))
expl_sounds=[
    pygame.mixer.Sound(os.path.join("sound","expl0.wav")),
    pygame.mixer.Sound(os.path.join("sound","expl1.wav"))
]
dead_sound=pygame.mixer.Sound(os.path.join("sound","rumble.ogg"))
shield_sound=pygame.mixer.Sound(os.path.join("sound","pow0.wav"))
gun_sound=pygame.mixer.Sound(os.path.join("sound","pow1.wav"))

pygame.mixer.music.load(os.path.join("sound","background.ogg"))
pygame.mixer.music.set_volume(0.3)

font_name="font.ttf"  #pygame.font.match_font("arial")

def show_text(surf,text,size,x,y):
    font=pygame.font.Font(font_name,size)
    text_surface=font.render(text,True,WHITE)
    text_rect=text_surface.get_rect()
    text_rect.centerx=x
    text_rect.top=y
    surf.blit(text_surface,text_rect)

def show_health(surf,health,x,y):
    if health<0:
        health=0
    bar_Length=100
    bar_Height=10
    fill=(health/100)*bar_Length
    outlines_rect=pygame.Rect(x,y,bar_Length,bar_Height)
    fill_rect=pygame.Rect(x,y,fill,bar_Height)
    pygame.draw.rect(surf,GREEN,fill_rect)
    pygame.draw.rect(surf,WHITE,outlines_rect,2)

def show_lives(surf,lives,image,x,y):
    for live in range(lives):
        image_rect=image.get_rect()
        image_rect.x=x+30*live
        image_rect.y=y
        surf.blit(image,image_rect)

def new_rock():
    rock=Rock()
    All_Sprites.add(rock)
    All_Rocks.add(rock)

def draw_init():
    screen.blit(background_image,(0,0))
    show_text(screen,"飛機大戰",62,Width/2,Heigth/4)
    show_text(screen,"按左右鍵移動飛機,按空格鍵發射子彈",22,Width/2,Heigth/2)
    show_text(screen,"按任意鍵開始",22,Width/2,Heigth*3/4)
    pygame.display.update()
    if_wait=True
    while if_wait:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit()
            elif event.type==pygame.KEYUP:
                if_wait=False


class Player(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.image=pygame.transform.scale(player_image,(50,40))
        self.image.set_colorkey(BLACK)
        self.rect=self.image.get_rect()
        self.radius=24
        self.rect.centerx=Width/2
        self.rect.bottom=Heigth-10
        self.speedx=5
        self.health=100
        self.lives=3
        self.hidden=False
        self.gun=1
    def shoot(self):
        if not(self.hidden):
            if self.gun==1:
                ammo=Ammo(self.rect.centerx,self.rect.centery)
                All_Sprites.add(ammo)
                All_Ammos.add(ammo)
                ammo_sound.play()
            else:
                ammo1=Ammo(self.rect.left,self.rect.centery)
                ammo2=Ammo(self.rect.right,self.rect.centery)
                All_Sprites.add(ammo1)
                All_Sprites.add(ammo2)
                All_Ammos.add(ammo1)
                All_Ammos.add(ammo2)
                ammo_sound.play()
    def hide(self):
        self.hidden=True
        self.hiding_time=pygame.time.get_ticks()
        self.rect.center=(Width/2,Heigth+500)
    def update(self):
        key_pressed=pygame.key.get_pressed()
        if key_pressed[pygame.K_RIGHT]:
            self.rect.x+=self.speedx
        if key_pressed[pygame.K_LEFT]:
            self.rect.x-=self.speedx
        if self.rect.right>Width:
            self.rect.right=Width
        if self.rect.left<0:
            self.rect.left=0
        if self.hidden and pygame.time.get_ticks()-self.hiding_time>1000:
            self.hidden=False
            self.rect.centerx=Width/2
            self.rect.bottom=Heigth-20
        if self.gun>1 and pygame.time.get_ticks()-self.gun_time>=5000:
            self.gun=1

    def gun_up(self):
        self.gun+=1
        self.gun_time=pygame.time.get_ticks()

class Rock(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.original_image=random.choice(rock_imgs)
        self.image=self.original_image.copy()
        self.rect=self.image.get_rect()
        self.radius=self.rect.width/2.3
        pygame.draw.circle(self.image,RED,self.rect.center, self.radius)
        self.rect.x=random.randrange(0,Width-self.rect.width)
        self.rect.y=random.randrange(-180,-100)
        self.speedx=random.randint(-4,4)
        self.speedy=random.randint(2,9)
        self.rot_degree=random.randrange(-3,3)
        self.total_degree=0
    def slip(self):
        self.total_degree+=self.rot_degree
        self.total_degree%=360
        self.image=pygame.transform.rotate(self.original_image,self.total_degree)
        center=self.rect.center
        self.rect=self.image.get_rect()
        self.rect.center=center
    def update(self):
        self.slip()
        self.rect.x+=self.speedx
        self.rect.y+=self.speedy
        if self.rect.top>Heigth or self.rect.right<0 or self.rect.left>Width:
            self.rect.x = random.randrange(0,Width-self.rect.width)
            self.rect.y = random.randrange(-100,-40)
            self.speedx = random.randint(-4,4)
            self.speedy = random.randint(2,9)

class Ammo(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.image=ammo_image
        self.image.set_colorkey(BLACK)
        self.rect=self.image.get_rect()
        self.rect.x=x
        self.rect.y=y
        self.speedy=-10
    def update(self):
        self.rect.y+=self.speedy
        if self.rect.bottom<0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self,center,size):
        pygame.sprite.Sprite.__init__(self)
        self.size=size
        self.image=expl_animation[self.size][0]
        self.rect=self.image.get_rect()
        self.rect.center=center
        self.frame=0
        self.last_update=pygame.time.get_ticks()
    def update(self):
        present_time=pygame.time.get_ticks()
        if present_time-self.last_update>50:
            self.last_update=present_time
            self.frame+=1
            if self.frame==len(expl_animation[self.size]):
                self.kill()
            else:
                self.image=expl_animation[self.size][self.frame]
                center=self.rect.center
                self.rect=self.image.get_rect()
                self.rect.center=center

class Power(pygame.sprite.Sprite):
    def __init__(self,center):
        pygame.sprite.Sprite.__init__(self)
        self.type=random.choice(['shield','gun'])
        self.image=power_images[self.type]
        self.image.set_colorkey(BLACK)
        if self.type=='shield':
            shield_sound.play()
        elif self.type=='gun':
            gun_sound.play()
        self.rect=self.image.get_rect()
        self.rect.center=center
        self.speedy=3
    def update(self):
        self.rect.y+=self.speedy
        if self.rect.top>Heigth:
            self.kill()

show_init=True
if_Running=True
while if_Running:
    if show_init:
        draw_init()
        show_init=False
        All_Sprites=pygame.sprite.Group()
        All_Ammos=pygame.sprite.Group()
        All_Rocks=pygame.sprite.Group()
        All_Powers=pygame.sprite.Group()
        player=Player()
        score=0
        pygame.mixer.music.play(-1)
        All_Sprites.add(player)
        for i in range(10):
            new_rock()

    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            if_Running=False
        elif event.type==pygame.KEYDOWN:
            if event.key==pygame.K_SPACE:
                player.shoot()
    screen.fill(WHITE)
    screen.blit(background_image,(0,0))
    All_Sprites.draw(screen)
    show_text(screen,str(score),18,Width/2,0)
    show_health(screen,player.health,10,30)
    show_lives(screen,player.lives,mini_player_image,Width-100,15)
    All_Sprites.update()

    hits_of_rock_ammo=pygame.sprite.groupcollide(All_Rocks,All_Ammos,True,True)
    for hit in hits_of_rock_ammo:
        random.choice(expl_sounds).play()
        explosion=Explosion(hit.rect.center,"lg")
        All_Sprites.add(explosion)
        new_rock()
        score+=int(hit.radius)
        if random.choice([True,False,False]):
            power=Power(hit.rect.center)
            All_Sprites.add(power)
            All_Powers.add(power)

    hits_of_power_airplane=pygame.sprite.spritecollide(player,All_Powers,True)
    for hit in hits_of_power_airplane:
        if hit.type=="shield":
            player.health+=20
            if player.health>100:
                player.health=100
        elif hit.type=="gun":
            player.gun_up()

    hits_of_rock_airplane=pygame.sprite.spritecollide(player,All_Rocks,True,pygame.sprite.collide_circle)
    for hit in hits_of_rock_airplane:
        player.health-=hit.radius
        new_rock()
        explosion=Explosion(hit.rect.center, "sm")
        All_Sprites.add(explosion)
        if player.health<=0:
            Death_explosion=Explosion(player.rect.center, "player")
            All_Sprites.add(Death_explosion)
            dead_sound.play()
            player.lives-=1
            player.health=100
            player.hide()
        if player.lives==0:
            show_init=True
    pygame.display.update()
pygame.quit()