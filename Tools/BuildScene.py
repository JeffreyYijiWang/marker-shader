"""Run via UE 5.8 ExecutePythonScript in a fresh MarkerStudio project."""
import os
import unreal as u

lib = u.EditorAssetLibrary
tools = u.AssetToolsHelpers.get_asset_tools()
mel = u.MaterialEditingLibrary
levels = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
path = '/Game/Marker/'
level = path + 'Gallery'
V, R, C = u.Vector, u.Rotator, u.LinearColor

def setp(obj, **props):
    for key, value in props.items():
        obj.set_editor_property(key, value)
    return obj

def asset(name, kind=u.Material, factory=u.MaterialFactoryNew):
    value = lib.load_asset(path+name) if lib.does_asset_exist(path+name) else tools.create_asset(name,path.rstrip('/'),kind,factory())
    assert value, name
    if kind == u.Material:
        mel.delete_all_material_expressions(value)
    return value

def node(mat, kind, x, y, **props):
    return setp(mel.create_material_expression(mat,kind,x,y), **props)

def save(mat):
    if isinstance(mat,u.Material):
        mel.recompile_material(mat)
    assert lib.save_loaded_asset(mat,False)

def variant(name, parent, **values):
    mi = asset(name, u.MaterialInstanceConstant, u.MaterialInstanceConstantFactoryNew)
    mel.set_material_instance_parent(mi,parent)
    for key,value in values.items():
        if isinstance(value,C):
            mel.set_material_instance_vector_parameter_value(mi,key,value)
        else:
            mel.set_material_instance_scalar_parameter_value(mi,key,value)
    mel.update_material_instance(mi)
    save(mi)
    return mi

pp = asset('M_Marker')
setp(pp,material_domain=u.MaterialDomain.MD_POST_PROCESS,
     blendable_location=u.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
ids = u.SceneTextureId
scene = dict(Original=ids.PPI_POST_PROCESS_INPUT0,Zin=ids.PPI_SCENE_DEPTH,CustomZ=ids.PPI_CUSTOM_DEPTH,Stencil=ids.PPI_CUSTOM_STENCIL)
params = dict(Mode=0,StencilID=1,Bits=255,SkipSky=0,Strength=1,Nib=12,
              Bands=8,Paper=1,Watercolor=0,Debug=0)
inputs = [setp(u.CustomInput(),input_name=k) for k in [*scene,*params]]
with open(os.path.join(u.Paths.project_dir(),'Shaders','Marker.ush')) as source:
    shader=node(pp,u.MaterialExpressionCustom,-450,0,inputs=inputs,code=source.read(),
                output_type=u.CustomMaterialOutputType.CMOT_FLOAT3,description='Marker on Xuan')
for i,(key,index) in enumerate(scene.items()):
    tex=node(pp,u.MaterialExpressionSceneTexture,-1050,i*230,scene_texture_id=index)
    assert mel.connect_material_expressions(tex,'',shader,key),key
for i,(key,value) in enumerate(params.items()):
    param=node(pp,u.MaterialExpressionScalarParameter,-800,i*155,parameter_name=key,default_value=float(value))
    assert mel.connect_material_expressions(param,'',shader,key),key
assert mel.connect_material_property(shader,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
save(pp)
full=variant('MI_Marker_Gallery',pp,Mode=1)
variant('MI_Watercolor',pp,Mode=1,Watercolor=1,Nib=18)
variant('MI_Selected',pp,Mode=0)

base=asset('M_Clay')
color=node(base,u.MaterialExpressionVectorParameter,-400,0,parameter_name='Color',default_value=C(.6,.5,.4,1))
assert mel.connect_material_property(color,'',u.MaterialProperty.MP_BASE_COLOR)
# A small ambient term keeps shaded planes colorful with dynamic lighting.
glow=node(base,u.MaterialExpressionMultiply,-195,240,const_b=.19)
assert mel.connect_material_expressions(color,'',glow,'A')
assert mel.connect_material_property(glow,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
save(base)
colors={'Chalk':(.91,.84,.68),'Pool':(.025,.39,.47),'Cobalt':(.028,.106,.42),
        'Vermilion':(.93,.105,.042),'Marigold':(.98,.49,.035),'Rose':(.91,.36,.32),
        'Mint':(.29,.68,.57),'Mist':(.54,.72,.81)}
mats={name:variant('MI_'+name,base,Color=C(*rgb,1)) for name,rgb in colors.items()}
if lib.does_asset_exist(level):
    assert levels.load_level(level)
    for actor in actors.get_all_level_actors():
        if actor.get_actor_label().startswith('Ink | '):
            actors.destroy_actor(actor)
else:
    assert levels.new_level(level)

def spawn(kind,name,xyz,rot=R()):
    obj=actors.spawn_actor_from_class(kind,V(*xyz)+V(1000,0,-220),rot)
    obj.set_actor_label('Ink | '+name)
    return obj

def form(mesh,paint,xyz,dimensions,yaw=0,tag=False):
    obj=spawn(u.StaticMeshActor,paint+' '+mesh,xyz,R(yaw=yaw))
    comp=obj.static_mesh_component
    comp.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+mesh))
    comp.set_material(0,mats[paint])
    obj.set_actor_scale3d(V(*[n/100 for n in dimensions]))
    if tag:
        comp.set_render_custom_depth(True)
        comp.set_custom_depth_stencil_value(1)
    return obj

form('Cube','Chalk',(0,0,-10),(4000,4000,20))
form('Cube','Mist',(550,0,500),(20,4000,1200))
form('Cylinder','Chalk',(0,0,18),(680,680,36))
form('Cube','Cobalt',(94,-130,159),(154,166,246),-17)
form('Sphere','Marigold',(94,-130,355),(146,146,146))
form('Cylinder','Pool',(120,91,116),(200,200,160))
form('Cylinder','Mint',(120,91,209),(210,210,26))
form('Cone','Vermilion',(120,91,316),(177,177,188))
form('Sphere','Vermilion',(-98,-75,134),(196,196,196),tag=True)
form('Cube','Marigold',(-117,113,91),(110,110,110),24)
form('Sphere','Cobalt',(-117,113,189),(86,86,86))
form('Cylinder','Rose',(-40,-241,91),(92,92,110))
form('Sphere','Chalk',(-40,-241,190),(88,88,88))
form('Sphere','Pool',(-225,29,76),(80,80,80))
form('Cylinder','Cobalt',(20,248,76),(108,108,80))
form('Cone','Chalk',(20,248,166),(90,90,100))

light=spawn(u.DirectionalLight,'Sun',(-400,-330,620),R(pitch=-49,yaw=56))
lc=light.get_component_by_class(u.DirectionalLightComponent)
lc.set_mobility(u.ComponentMobility.MOVABLE)
lc.set_intensity(4.2)
vol=spawn(u.PostProcessVolume,'Marker controls',(0,0,0))
settings=vol.get_editor_property('settings')
setp(settings,weighted_blendables=u.WeightedBlendables(array=[u.WeightedBlendable(weight=1.,object=full)]))
setp(vol,unbound=True,settings=settings)
pos,rot=V(0,0,237),R(pitch=-14.8)
spawn(u.PlayerStart,'Start',(-1200,0,130))
cam=spawn(u.CameraActor,'Still life',(-1000,0,457),rot)
setp(cam,auto_activate_for_player=u.AutoReceiveInput.PLAYER0)
setp(cam.camera_component,field_of_view=47,constrain_aspect_ratio=False)
if 'pythonscript -script' not in u.SystemLibrary.get_command_line().lower():
    u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(pos,rot)
assert levels.save_current_level()
entries = vol.get_editor_property("settings").get_editor_property("weighted_blendables").get_editor_property("array")
assert vol.get_editor_property('unbound') and len(entries)==1
assert entries[0].get_editor_property('object')==full
assert mel.get_material_instance_scalar_parameter_value(full,'Mode')==1
assert cam.get_editor_property('auto_activate_for_player')==u.AutoReceiveInput.PLAYER0
assert lib.does_asset_exist(level)
u.log('GALLERY SAVED')
