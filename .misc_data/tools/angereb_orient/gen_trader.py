"""Karim, the caravanserai keeper: third-party trader of the fortress island in the Orient session.

python gen_trader.py "<mod root>" <vanilla 120283.xml (Angereb profile, for the male message skeleton)>

Writes / updates (idempotent):
  assets_includes/assets_profile_karim_orient.xml        Profile_3rdParty 1404008202 (participant Mod13)
  assets_includes/buildings/assets_kontor_karim.xml      kontor 1404008201, quest lighthouse 1404008204
  assets_includes/islands/assets_orient_storyisland_02.xml   Island 1404008200, label karim_orient_island
  assets_includes/reward_pools/trade/assets_karim_orient.xml item pool 1404008210
  index includes, FixedPreplacedParticipants of the Orient map template, texts in 13 languages
The voice lines (PaMSy 1404008203, bank, subtitles) are separate: audio/voices/*karim*, profiles/assets_pamsy_karim.xml.
"""
import os, re, sys

MOD = sys.argv[1]
VANILLA_PROFILE = sys.argv[2]
INC = os.path.join(MOD, 'data/config/export/main/asset/assets_includes')
DST = 'data/graphics/buildings/orient/angereb'

def write(rel, s):
    p = os.path.join(INC, rel)
    open(p, 'w', encoding='utf-8', newline='\r\n').write(s.replace('\r\n', '\n'))
    print('wrote', rel)

def read(rel):
    return open(os.path.join(INC, rel), encoding='utf-8').read().replace('\r\n', '\n')

def include(index, name, after=None):
    s = read(index)
    line = '    <Include File="%s" />' % name
    if name in s:
        return
    if after and after in s:
        s = re.sub(r'(.*%s.*\n)' % re.escape(after), lambda m: m.group(1) + line + '\n', s, 1)
    else:
        s = s.replace('</ModOps>', line + '\n\n</ModOps>', 1)
    write(index, s)

# ------------------------------------------------------------------ profile
def indent(block, n):
    return '\n'.join((' ' * n + l if l.strip() else l) for l in block.split('\n'))

def stage(goods, prod, items, ships, fleet=0):
    g = ''.join('''
                                <Item>
                                    <Good>%d</Good>
                                    <ProductionPerMinute>%d</ProductionPerMinute>
                                </Item>''' % (x, prod) for x in goods)
    o = ''.join('''
                                        <Item>
                                            <Good>%d</Good>
                                        </Item>''' % x for x in goods)
    s = ''.join('''
                                <Item>
                                    <ShipAsset>%d</ShipAsset>
                                    <Weight>%d</Weight>
                                </Item>''' % x for x in ships)
    f = ('''
                                <Item>
                                    <ShipAsset>1404005167</ShipAsset>
                                    <Amount>%d</Amount>
                                </Item>
                            ''' % fleet) if fleet else '\n                            '
    return '''
                            <TradeFleet>%s</TradeFleet>
                            <GoodsProduction>%s
                            </GoodsProduction>
                            <OfferingGoods>
                                <Item>
                                    <GoodSets>%s
                                    </GoodSets>
                                </Item>
                            </OfferingGoods>
                            <PreferedGoods>
                                <Item>
                                    <Product>1404000250</Product>
                                    <PriceMultiplier>3</PriceMultiplier>
                                    <ReputationMultiplier>2</ReputationMultiplier>
                                </Item>
                            </PreferedGoods>
                            <ShipsForSale>%s
                            </ShipsForSale>
                            <OfferingItems>1404008210</OfferingItems>
                            <MaxItemsToOffer>%d</MaxItemsToOffer>
                        ''' % (f, g, o, s, items)

DATES, CAMELS, TOOLS, TEA, COPPER, SABERS, TURBANS = 1888999749, 1404000235, 1500010153, 1400201044, 1404005109, 1404000238, 1404000283
DHOW, BAGHLAH = (1404005167, 2), (1404009702, 1)
STAGES = [
    ('EarlyGame', stage([DATES, CAMELS], 2, 3, [DHOW])),
    ('EarlyMidGame', stage([DATES, CAMELS, TOOLS], 3, 4, [DHOW])),
    ('MidGame', stage([DATES, CAMELS, TOOLS, TEA], 4, 5, [DHOW, BAGHLAH], 1)),
    ('LateMidGame', stage([DATES, CAMELS, TOOLS, TEA, COPPER], 5, 6, [DHOW, BAGHLAH], 1)),
    ('LateGame', stage([CAMELS, TOOLS, TEA, COPPER, SABERS], 6, 8, [DHOW, BAGHLAH], 2)),
    ('EndGame', stage([CAMELS, TEA, COPPER, SABERS, TURBANS], 7, 12, [DHOW, BAGHLAH], 2)),
]

def profile():
    s = read('assets_profile_kahina_orient.xml')
    van = open(VANILLA_PROFILE, encoding='utf-8').read().replace('\r\n', '\n')
    msgs = re.search(r'    <ParticipantMessages>\n      <MessageTriggers>.*?\n    </ParticipantMessages>', van, re.S).group(0)
    msgs = indent('\n'.join(l[4:] for l in msgs.split('\n')), 16)
    def rep(pattern, new, flags=re.S):
        nonlocal s
        s, n = re.subn(pattern, lambda m: new, s, 1, flags)
        assert n == 1, pattern
    rep(r'                <Standard>.*?</Standard>', '''                <Standard>
                    <GUID>1404008202</GUID>
                    <Name>Third_party_Karim (Caravanserai Keeper Orient)</Name>
                    <IconFilename>data/ui/2kimages/main/profiles/portrait_1404_caravanserai_keeper.png</IconFilename>
                </Standard>''')
    rep(r'                <Text>.*?</Text>\n                <Profile>.*?</Profile>', '''                <Text>
                    <LocaText>
                        <English>
                            <Text>Karim</Text>
                            <Status>Exported</Status>
                        </English>
                    </LocaText>
                </Text>
                <Profile>
                    <ProfilePicture>data/ui/2kimages/main/profiles/portrait_1404_caravanserai_keeper.png</ProfilePicture>
                    <Portrait>1404004606</Portrait>
                    <CompanyIcon>501296</CompanyIcon>
                    <InfoCornerInfoTip>25000162</InfoCornerInfoTip>
                    <InfoCornerDescription>4080</InfoCornerDescription>
                    <ParticipantID>Mod13</ParticipantID>
                    <NotificationBackground>data/ui/2kimages/main/assets/character_bg/bgr_character_07.png</NotificationBackground>
                    <QuestStarterObject>1404008204</QuestStarterObject>
                    <QuestPoolList />
                    <DefaultColor>Color11</DefaultColor>
                    <BackgroundText>1404008207</BackgroundText>
                    <MoodImage>data/ui/2kimages/main/assets/thirdparty_islandbar/bg_islandbar_esskoping.png</MoodImage>
                </Profile>''')
    rep(r'                <ParticipantMessages>\n                    <MessageTriggers>.*?\n                </ParticipantMessages>', msgs)
    rep(r'<DefaultParticipant>Mod12</DefaultParticipant>', '<DefaultParticipant>Mod13</DefaultParticipant>')
    rep(r'                <Trader>.*?</Trader>', '''                <Trader>
                    <ShipTrader>1</ShipTrader>
                    <SellShipCooldown>300000</SellShipCooldown>
                    <SellShipRequestNotification>500997</SellShipRequestNotification>
                    <BuyShipRequestNotification>500998</BuyShipRequestNotification>
                    <Progression>
''' + ''.join('                        <%s>%s</%s>\n' % (n, b, n) for n, b in STAGES) + '''                    </Progression>
                </Trader>''')
    rep(r'<ParticipantMessages>147</ParticipantMessages>', '<ParticipantMessages>1404008203</ParticipantMessages>')
    s = s.replace('<ModOps>\n', '''<ModOps>

    <!-- Karim, keeper of the caravanserai (Anno 1404): third-party trader on the fortress island in the east of the
         Orient session (vanilla Angereb, see islands/assets_orient_storyisland_02.xml). Portrait = the 1404
         caravanserai keeper (shared_portraits 31), voice lines = PaMSy 1404008203 (profiles/assets_pamsy_karim.xml).
         Sells caravan goods, Orient items and ships (Dhow, Baghlah); pays extra for hookahs.
         Generated by .misc_data/tools/angereb_orient/gen_trader.py. -->
''', 1)
    assert 'Mod12' not in s and 'Kahina' not in s and '1404000975' not in s, 'leftover Kahina reference'
    write('assets_profile_karim_orient.xml', s)

# ------------------------------------------------------------------ kontor, lighthouse, towers
def buildings():
    k = read('buildings/assets_kontor_trader.xml')
    m = re.search(r'        <Asset>.*?</Asset>\n', k, re.S).group(0)
    m = m.replace('<GUID>1404000974</GUID>', '<GUID>1404008201</GUID>').replace('<Name>Third_party_08_Orient</Name>', '<Name>Third_party_Karim_Orient_Kontor</Name>')
    m = m.replace("<Text>Madame Kahina's Harbour</Text>", "<Text>Karim's Caravanserai</Text>").replace('                    <TextOverride>100686</TextOverride>\n', '')
    m = m.replace('data/graphics/buildings/orient/kahina/kahina_kontor.cfg', DST + '/angereb_kontor.cfg').replace('Mod12', 'Mod13')
    m = m.replace('<TokenAsset>500497</TokenAsset>', '<TokenAsset>500494</TokenAsset>')
    m = m.replace('<MaximumHitPoints>5000</MaximumHitPoints>', '<MaximumHitPoints>8000</MaximumHitPoints>\n                    <HPBarOffset>15</HPBarOffset>')
    assert 'ahina' not in m and '1404000974' not in m
    def tower(guid, base, name, cfg):
        return '''
    <ModOp Type="addNextSibling" GUID="%d">
        <Asset>
            <BaseAssetGUID>%d</BaseAssetGUID>
            <Values>
                <Standard>
                    <GUID>%d</GUID>
                    <Name>%s</Name>
                </Standard>
                <Text>
                    <TextOverride>%d</TextOverride>
                </Text>
                <Object>
                    <Variations>
                        <Item>
                            <Filename>%s</Filename>
                        </Item>
                    </Variations>
                    <AssignDefaultParticipant>1</AssignDefaultParticipant>
                    <DefaultParticipant>Mod13</DefaultParticipant>
                </Object>
            </Values>
        </Asset>
    </ModOp>
''' % (base, base, guid, name, base, cfg)
    s = '''<ModOps>

    <!-- Karim's harbour (Orient fortress island): his kontor is the 1404 caravanserai on the fortress kontor's
         pier layout, the quest lighthouse is an Orient copy of the vanilla Angereb one
         (owner Mod13 instead of Africa_Angereb). No cannon towers: the island is a trading post, not a fortress in arms. Generated by .misc_data/tools/angereb_orient/gen_trader.py. -->
    <ModOp Type="addNextSibling" GUID="100686">
''' + m + '''    </ModOp>

    <ModOp Type="addNextSibling" GUID="119407">
        <Asset>
            <BaseAssetGUID>119407</BaseAssetGUID>
            <Values>
                <Standard>
                    <GUID>1404008204</GUID>
                    <Name>Third_party_Karim_Orient_Lighthouse</Name>
                    <IconFilename>data/ui/2kimages/main/profiles/portrait_1404_caravanserai_keeper.png</IconFilename>
                </Standard>
                <Text>
                    <LocaText>
                        <English>
                            <Text>Karim's Lighthouse</Text>
                            <Status>Exported</Status>
                        </English>
                    </LocaText>
                </Text>
                <Object>
                    <Variations>
                        <Item>
                            <Filename>%s/3rd_party_questobject.cfg</Filename>
                        </Item>
                    </Variations>
                    <AssignDefaultParticipant>1</AssignDefaultParticipant>
                    <DefaultParticipant>Mod13</DefaultParticipant>
                </Object>
            </Values>
        </Asset>
    </ModOp>
''' % DST + '''
</ModOps>
'''
    write('buildings/assets_kontor_karim.xml', s)

def island_and_pool():
    write('islands/assets_orient_storyisland_02.xml', '''<ModOps>

    <!-- Karim's fortress island: Orient copy of vanilla Angereb (colony02_storyisland_02), placed in the east of
         orient_wadi_al_zahir by the .a7tinfo (label karim_orient_island). -->
    <ModOp Type="addNextSibling" GUID="140373">
        <Asset>
            <Template>Island</Template>
            <Values>
                <Standard>
                    <GUID>1404008200</GUID>
                    <Name>orient_storyisland_02</Name>
                </Standard>
                <Island>
                    <NameOfIsland>karim_orient_island</NameOfIsland>
                </Island>
            </Values>
        </Asset>
    </ModOp>

</ModOps>
''')
    write('reward_pools/trade/assets_karim_orient.xml', '''<ModOps>

    <!-- Items Karim offers in his caravanserai: the Orient items and the lighthouse beacons, like Madame Kahina's
         Orient pool 1404000978 but without her Old World pools. -->
    <ModOp Type="addNextSibling" GUID="190387">
        <Asset>
            <Template>RewardItemPool</Template>
            <Values>
                <Standard>
                    <GUID>1404008210</GUID>
                    <Name>Third_party_Karim Orient</Name>
                </Standard>
                <RewardPool>
                    <ItemsPool>
                        <Item>
                            <ItemLink>1404000979</ItemLink>
                            <Weight>300</Weight>
                        </Item>
                        <Item>
                            <ItemLink>1404007040</ItemLink>
                            <Weight>60</Weight>
                        </Item>
                    </ItemsPool>
                </RewardPool>
                <Locked />
            </Values>
        </Asset>
    </ModOp>

</ModOps>
''')

def session():
    s = read('assets_session.xml')
    if '<ParticipantID>Mod13</ParticipantID>' in s:
        return
    old = '''                        <Item>
                            <ParticipantID>Third_party_08_Kahina</ParticipantID>
                        </Item>
'''
    assert old in s
    s = s.replace(old, old + '''                        <Item>
                            <ParticipantID>Mod13</ParticipantID>
                        </Item>
''', 1)
    write('assets_session.xml', s)

# ------------------------------------------------------------------ texts
BIO = {
 'english': "Karim keeps the largest caravanserai on the desert coast. Every caravan that crosses the dunes waters its camels behind his fortress walls, and no ship leaves his harbour with an empty hold.<br/>He greets each guest as an honoured sahib, swears that his camels are the fastest in the whole Orient, and has never been known to forget a favour - or a debt.",
 'german': "Karim führt die größte Karawanserei der Wüstenküste. Jede Karawane, die die Dünen durchquert, tränkt ihre Kamele hinter seinen Festungsmauern, und kein Schiff verlässt seinen Hafen mit leerem Laderaum.<br/>Er begrüßt jeden Gast als geehrten Sahib, schwört, dass seine Kamele die schnellsten im ganzen Orient sind, und hat noch nie einen Gefallen vergessen – oder eine Schuld.",
 'french': "Karim tient le plus grand caravansérail de la côte du désert. Chaque caravane qui traverse les dunes abreuve ses chameaux derrière les murs de sa forteresse, et aucun navire ne quitte son port la cale vide.<br/>Il accueille chaque hôte comme un sahib honoré, jure que ses chameaux sont les plus rapides de tout l'Orient, et n'a jamais oublié une faveur – ni une dette.",
 'italian': "Karim gestisce il più grande caravanserraglio della costa del deserto. Ogni carovana che attraversa le dune abbevera i cammelli dietro le mura della sua fortezza, e nessuna nave lascia il suo porto con la stiva vuota.<br/>Accoglie ogni ospite come un onorato sahib, giura che i suoi cammelli sono i più veloci di tutto l'Oriente e non ha mai dimenticato un favore... né un debito.",
 'spanish': "Karim regenta el mayor caravasar de la costa del desierto. Toda caravana que cruza las dunas abreva sus camellos tras los muros de su fortaleza, y ningún barco abandona su puerto con la bodega vacía.<br/>Recibe a cada huésped como a un honorable sahib, jura que sus camellos son los más veloces de todo Oriente y jamás ha olvidado un favor... ni una deuda.",
 'polish': "Karim prowadzi największy karawanseraj na pustynnym wybrzeżu. Każda karawana przemierzająca wydmy poi swoje wielbłądy za murami jego twierdzy, a żaden statek nie opuszcza jego portu z pustą ładownią.<br/>Każdego gościa wita jak czcigodnego sahiba, przysięga, że jego wielbłądy są najszybsze na całym Wschodzie, i nigdy nie zapomniał żadnej przysługi – ani długu.",
 'russian': "Карим держит самый большой караван-сарай на пустынном побережье. Каждый караван, пересекающий дюны, поит верблюдов за стенами его крепости, и ни один корабль не покидает его гавань с пустым трюмом.<br/>Каждого гостя он встречает как почтенного сахиба, клянётся, что его верблюды – самые быстрые на всём Востоке, и ещё ни разу не забыл ни услуги, ни долга.",
 'portuguese': "Karim gere o maior caravançarai da costa do deserto. Todas as caravanas que atravessam as dunas dão de beber aos camelos atrás das muralhas da sua fortaleza, e nenhum navio deixa o seu porto com o porão vazio.<br/>Recebe cada hóspede como um honrado sahib, jura que os seus camelos são os mais rápidos de todo o Oriente e nunca esqueceu um favor... nem uma dívida.",
 'brazilian': "Karim administra o maior caravançará da costa do deserto. Toda caravana que cruza as dunas dá de beber aos camelos atrás das muralhas de sua fortaleza, e nenhum navio deixa seu porto com o porão vazio.<br/>Ele recebe cada hóspede como um honrado sahib, jura que seus camelos são os mais rápidos de todo o Oriente e nunca esqueceu um favor... nem uma dívida.",
 'japanese': "カリムは砂漠の海岸で最大のキャラバンサライを営んでいます。砂丘を越えるキャラバンはみな彼の要塞の壁の内側でラクダに水を飲ませ、彼の港を空の船倉で出る船は一隻もありません。<br/>彼はどの客も名誉あるサヒブとして迎え、自分のラクダこそオリエントで最も速いと誓い、受けた恩も貸した借りも決して忘れません。",
 'korean': "카림은 사막 해안에서 가장 큰 카라반세라이를 운영합니다. 사구를 건너는 모든 대상은 그의 요새 성벽 안에서 낙타에게 물을 먹이고, 그의 항구를 빈 선창으로 떠나는 배는 한 척도 없습니다.<br/>그는 모든 손님을 존귀한 사히브로 맞이하고, 자신의 낙타가 온 오리엔트에서 가장 빠르다고 맹세하며, 은혜도 빚도 결코 잊지 않습니다.",
 'chinese': "卡里姆经营着沙漠海岸最大的商队驿站。每一支穿越沙丘的商队都在他的要塞城墙内饮骆驼，没有一艘船会空着货舱离开他的港口。<br/>他把每位客人都奉为尊贵的老爷，发誓他的骆驼是整个东方最快的，而且从不忘记一份恩情——或一笔债。",
 'taiwanese': "卡里姆經營著沙漠海岸最大的商隊驛站。每一支穿越沙丘的商隊都在他的要塞城牆內讓駱駝飲水，沒有一艘船會空著貨艙離開他的港口。<br/>他把每位客人都奉為尊貴的老爺，發誓他的駱駝是整個東方最快的，而且從不忘記一份恩情——或一筆債。",
}
NAMES = {  # language: (kontor, Karim, lighthouse)
 'english': ("Karim's Caravanserai", "Karim", "Karim's Lighthouse"),
 'german': ("Karims Karawanserei", "Karim", "Karims Leuchtturm"),
 'french': ("Caravansérail de Karim", "Karim", "Phare de Karim"),
 'italian': ("Caravanserraglio di Karim", "Karim", "Faro di Karim"),
 'spanish': ("Caravasar de Karim", "Karim", "Faro de Karim"),
 'polish': ("Karawanseraj Karima", "Karim", "Latarnia Karima"),
 'russian': ("Караван-сарай Карима", "Карим", "Маяк Карима"),
 'portuguese': ("Caravançarai de Karim", "Karim", "Farol de Karim"),
 'brazilian': ("Caravançará de Karim", "Karim", "Farol de Karim"),
 'japanese': ("カリムのキャラバンサライ", "カリム", "カリムの灯台"),
 'korean': ("카림의 카라반세라이", "카림", "카림의 등대"),
 'chinese': ("卡里姆的商队驿站", "卡里姆", "卡里姆的灯塔"),
 'taiwanese': ("卡里姆的商隊驛站", "卡里姆", "卡里姆的燈塔"),
}
def esc(x):
    return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def texts():
    en = NAMES['english']
    rows = [(1404008201, 'HarborWarehouse7', 'Third_party_Karim_Orient_Kontor', 0), (1404008202, 'Profile_3rdParty', 'Third_party_Karim (Caravanserai Keeper Orient)', 1),
            (1404008204, 'QuestLighthouse', 'Third_party_Karim_Orient_Lighthouse', 2), (1404008207, 'Text', 'Karim background text', None)]
    for lang in NAMES:
        p = os.path.join(MOD, 'data/config/gui/texts_%s.xml' % lang)
        s = open(p, encoding='utf-8', newline='').read()
        if '<GUID>1404008201</GUID>' in s:
            continue
        nl = '\r\n' if '\r\n' in s else '\n'
        block = ''
        for guid, tmpl, name, i in rows:
            txt = NAMES[lang][i] if i is not None else BIO[lang]
            eng = en[i] if i is not None else BIO['english']
            block += '    <Text>%s      <GUID>%d</GUID>%s      <!-- %s | %s | %s -->%s      <Text>%s</Text>%s    </Text>%s' % (
                nl, guid, nl, tmpl, name, esc(eng).replace('--', '-'), nl, esc(txt), nl, nl)
        anchor = '    <Text>%s      <GUID>1404008331</GUID>' % nl
        assert anchor in s, lang
        s = s.replace(anchor, block + anchor, 1)
        open(p, 'w', encoding='utf-8', newline='').write(s)
        print('texts', lang)
    # the background text needs an asset of its own
    write('texts/assets_karim.xml', '''<ModOps>

    <!-- Karim's biography in the diplomacy / trader screen (Profile BackgroundText of 1404008202) -->
    <ModOp Type="addNextSibling" GUID="18115">
        <Asset>
            <Template>Text</Template>
            <Values>
                <Standard>
                    <GUID>1404008207</GUID>
                    <Name>Karim background text</Name>
                </Standard>
                <Text>
                    <LocaText>
                        <English>
                            <Text>%s</Text>
                            <Status>Exported</Status>
                        </English>
                    </LocaText>
                </Text>
            </Values>
        </Asset>
    </ModOp>

</ModOps>
''' % esc(BIO['english']))

profile()
buildings()
island_and_pool()
session()
texts()
include('assets__index.xml', 'assets_profile_karim_orient.xml', 'assets_profile_kahina_orient.xml')
include('buildings/assets__index.xml', 'assets_kontor_karim.xml', 'assets_kahina_orient.xml')
include('buildings/assets__index.xml', 'assets_angereb_orient.xml', 'assets_kontor_karim.xml')
include('islands/assets__index.xml', 'assets_orient_storyisland_02.xml', 'assets_orient_3rdparty08_01.xml')
include('reward_pools/trade/assets__index.xml', 'assets_karim_orient.xml', 'assets_third_party_08_orient.xml')
include('texts/assets__index.xml', 'assets_karim.xml')
