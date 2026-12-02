# 当前人工机构名单

共 **337 家**：S / 100 分 **70 家**、A / 80 分 **221 家**、B / 60 分 **46 家**。分值是面向人形机器人跟踪、柔顺控制与操作（manipulation）方向的阅读偏好，人工名单优先于辅助评估；未收录机构仍可走辅助评估或中性分。

## 2026-12-02 人形方向重构与补全说明

基于近 20 个发榜日 752 条真实论文署名记录审计与全球人形/具身研究格局，对原有 232 家名单进行了系统补全与重评（现共 337 家）：

- **补全遗漏的人形/具身核心机构**：新增 Amazon FAR、Horizon Robotics（地平线 / D-Robotics）、ByteDance Seed、Tencent Robotics X、BIGAI（北京通用人工智能研究院）、上海期智研究院、Simon Fraser University、OpenAI、Huawei、Alibaba DAMO、Ant Group / Robbyant、Xiaomi Robotics、Meituan、Oregon State、University of Notre Dame、TU Wien、University of Pisa、University of Twente、DFKI、Mila、上海创智学院、中关村学院、深圳理工大学等。
- **按人形/控制/操作实力重评**：将 UCSD、Georgia Tech、UT Austin、Caltech、UMich、UW、UPenn、NYU、Columbia、EPFL、IIT（Istituto Italiano di Tecnologia）、DLR、MPI-IS、TU Delft、TU Darmstadt、HKU、UTokyo、IHMC、TRI、Meta AI、BAAI、北京人形机器人创新中心升至 S；将此前因 B 档被误杀的 ShanghaiTech、UCLA、Harvard、Northeastern、Purdue、Institute of Science Tokyo、TU Berlin、A*STAR、Aalto、CityUHK、Sunday Robotics、World Labs、Dyna Robotics、Genesis AI、小鹏机器人、魔法原子等升至 A。
- **修复别名与编码盲区**：补充意大利语/德语/英文官方名（如 `Istituto Italiano di Tecnologia`、`Technische Universität Darmstadt`、`Humanoid Robot (Shanghai) Co., Ltd.`、`OpenLoong`、`X-Humanoid`、`Spirit.AI`、`FieldAI`）；`normalize()` 同步支持折叠拉丁变音符、PDF 断裂变音符及弯引号。
- **配合新排序门控**：当前配置使用相关性 75% + 机构偏好 25%、中性基线 0.70、高相关保护 `high_relevance_bypass = 0.85`（核心人形高相关论文不受 B 档硬过滤误杀）。

## S / 100 分（70 家）

| 机构 | 识别别名 | 来源 |
| --- | --- | --- |
| 1X Technologies | 1X Technologies、1X Robotics | 原有规则（补全别名） |
| Agibot / 智元机器人 | Agibot、智元机器人、Agibot / 智元机器人、智元机器人（AgiBot）、AgiBot、AgiBot Research | 原有规则（补全别名） |
| Agility Robotics | Agility Robotics | 原有规则 |
| Allen Institute for AI | Allen Institute for AI、Ai2、Allen Institute for AI（Ai2）、Allen Institute for Artificial Intelligence | 原有规则 |
| Amazon FAR | Amazon FAR、Amazon FAR (Frontier AI & Robotics)、Amazon Frontier AI & Robotics、Frontier AI & Robotics、Amazon Robotics、Amazon Science | 人形方向新增 |
| Apptronik | Apptronik | 原有规则 |
| Beijing Academy of Artificial Intelligence | Beijing Academy of Artificial Intelligence、北京智源人工智能研究院、BAAI、北京智源人工智能研究院（BAAI） | 人形方向重评（80→100） |
| Beijing Innovation Center of Humanoid Robotics | Beijing Innovation Center of Humanoid Robotics、北京人形机器人创新中心、Beijing Innovation Center of Humanoid Robots、X-Humanoid、Beijing Humanoid Robot Innovation Center、天工机器人 | 人形方向重评（80→100） |
| Beijing Institute for General Artificial Intelligence | Beijing Institute for General Artificial Intelligence、BIGAI、State Key Laboratory of General Artificial Intelligence, BIGAI、State Key Laboratory of General Artificial Intelligence、State Key Lab of General AI、北京通用人工智能研究院 | 人形方向新增 |
| Boston Dynamics | Boston Dynamics、波士顿动力 | 原有规则 |
| ByteDance Seed | ByteDance Seed、ByteDance Research、ByteDance、字节跳动、字节跳动Seed | 人形方向新增 |
| California Institute of Technology | California Institute of Technology、Caltech、加州理工学院、加州理工、Caltech（加州理工） | 人形方向重评（80→100） |
| Carnegie Mellon University | Carnegie Mellon University、Carnegie Mellon、CMU、卡内基梅隆大学、Carnegie Mellon University（CMU） | 原有规则 |
| Chinese University of Hong Kong | Chinese University of Hong Kong、CUHK、香港中文大学、香港中文大学（CUHK） | 原有规则 |
| Columbia University | Columbia University、哥伦比亚大学、Columbia University（哥伦比亚大学） | 人形方向重评（80→100） |
| Delft University of Technology | Delft University of Technology、TU Delft、代尔夫特理工大学、代尔夫特理工、TU Delft（代尔夫特理工）、Delft Center for Systems and Control | 人形方向重评（80→100） |
| EPFL | EPFL、École polytechnique fédérale de Lausanne、洛桑联邦理工学院、洛桑联邦理工、EPFL（洛桑联邦理工）、Ecole Polytechnique Federale de Lausanne、Swiss Federal Institute of Technology Lausanne、LASA, EPFL | 人形方向重评（80→100） |
| ETH Zurich | ETH Zurich、ETH Zürich、Swiss Federal Institute of Technology Zurich、苏黎世联邦理工学院、苏黎世联邦理工、ETH Zurich（苏黎世联邦理工） | 原有规则 |
| Figure AI（整名匹配） | Figure AI、Figure Robotics、Figure, Inc.、Figure Inc.、Figure | 原有规则 |
| Galbot / 银河通用 | Galbot、Galaxy General Robotics、银河通用、Galbot / 银河通用、银河通用（Galbot）、Beijing Galbot、Galbot Robotics | 原有规则（补全别名） |
| Georgia Institute of Technology | Georgia Institute of Technology、Georgia Tech、佐治亚理工学院、佐治亚理工、Georgia Tech（佐治亚理工）、Georgia Inst. of Technology、Georgia Inst of Technology、GaTech | 人形方向重评（80→100） |
| German Aerospace Center | German Aerospace Center、DLR、German Aerospace Center（DLR）、Deutsches Zentrum für Luft- und Raumfahrt | 人形方向重评（80→100） |
| Google（整名匹配） | Google、Google LLC、Google Inc. | 人形方向新增 |
| Google DeepMind | Google DeepMind、Google Robotics、DeepMind、Google Research、Google Brain | 原有规则（补全别名） |
| Hong Kong University of Science and Technology | Hong Kong University of Science and Technology、HKUST、香港科技大学、香港科技大学（HKUST） | 原有规则 |
| Horizon Robotics | Horizon Robotics、地平线、D-Robotics、地瓜机器人、Horizon Robotics Inc. | 人形方向新增 |
| IHMC | IHMC、Institute for Human and Machine Cognition、Florida Institute for Human and Machine Cognition、IHMC Robotics | 人形方向重评（80→100） |
| Institute of Automation, Chinese Academy of Sciences | Institute of Automation, Chinese Academy of Sciences、中国科学院自动化研究所、Institute of Automation Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Automation、Chinese Academy of Sciences Institute of Automation、CAS Institute of Automation、CASIA、中科院自动化所、Institute of Automation, CAS、Institute of Automation (CAS)、Institute of Automation,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Automation、Institute of Automation,CAS、Institute of Automation(CAS) | 原有规则 |
| Italian Institute of Technology | Italian Institute of Technology、Italian Institute of Technology（IIT）、Istituto Italiano di Tecnologia、IIT Genoa、IIT Genova、Italian Institute of Technology (IIT)、Istituto Italiano di Tecnologia (IIT) | 人形方向重评（80→100） |
| KAIST | KAIST、Korea Advanced Institute of Science and Technology、韩国科学技术院、KAIST（韩国科学技术院） | 原有规则 |
| Massachusetts Institute of Technology | Massachusetts Institute of Technology、MIT、麻省理工学院、MIT（麻省理工学院） | 原有规则 |
| Max Planck Institute for Intelligent Systems | Max Planck Institute for Intelligent Systems、MPI-IS、MPI for Intelligent Systems | 人形方向重评（80→100） |
| Meta（整名匹配） | Meta、Meta Inc.、Meta Platforms, Inc. | 人形方向新增 |
| Meta AI | Meta AI、Meta Reality Labs、FAIR, Meta、Meta Platforms、Facebook AI Research、Meta FAIR、Meta AI（FAIR）、Meta Robotics、FAIR, Meta AI | 人形方向重评（80→100） |
| Nanyang Technological University | Nanyang Technological University、南洋理工大学、NTU、Nanyang Technological University（NTU） | 原有规则 |
| National University of Singapore | National University of Singapore、新加坡国立大学、NUS、National University of Singapore（NUS） | 原有规则 |
| New York University | New York University、NYU、纽约大学、New York University（NYU） | 人形方向重评（80→100） |
| NVIDIA | NVIDIA、英伟达、NVIDIA GEAR / Research、NVIDIA GEAR、NVIDIA Research、NVIDIA Robotics、NVIDIA Corporation | 原有规则（补全别名） |
| OpenAI | OpenAI、OpenAI Robotics | 人形方向新增 |
| Peking University | Peking University、北京大学、PKU、CFCS, Peking University | 原有规则（补全别名） |
| Physical Intelligence（整名匹配） | Physical Intelligence、Physical Intelligence Inc.、Physical Intelligence, Inc.、Physical Intelligence（π）、Physical Intelligence (PI) | 原有规则 |
| Robotics and AI Institute | Robotics and AI Institute、Robotics & AI Institute、The Robotics and AI Institute、RAI Institute、Robotics & AI Institute（RAI）、Robotics and Artificial Intelligence Institute、Boston Dynamics AI Institute、BD AI Institute、The AI Institute | 原有规则（补全别名） |
| Shanghai Artificial Intelligence Laboratory | Shanghai Artificial Intelligence Laboratory、上海人工智能实验室、Shanghai AI Laboratory、Shanghai AI Lab、PJLab、浦江实验室 | 原有规则（补全别名） |
| Shanghai Jiao Tong University | Shanghai Jiao Tong University、Shanghai Jiaotong University、SJTU、上海交通大学 | 原有规则 |
| Shanghai Qi Zhi Institute | Shanghai Qi Zhi Institute、Shanghai Qizhi Institute、上海期智研究院 | 人形方向新增 |
| Simon Fraser University | Simon Fraser University、SFU | 人形方向新增 |
| Skild AI | Skild AI | 原有规则 |
| Stanford University | Stanford University、Stanford、斯坦福大学、斯坦福、Stanford University（斯坦福） | 原有规则 |
| Technical University of Munich | Technical University of Munich、Technische Universität München、慕尼黑工业大学、TUM、Technical University of Munich（TUM） | 原有规则 |
| Tencent Robotics X | Tencent Robotics X、Robotics X、腾讯 Robotics X、腾讯机器人实验室、Tencent AI Lab、Tencent | 人形方向新增 |
| Tesla | Tesla、Tesla / Optimus、Tesla, Inc.、Tesla Inc.、Tesla Optimus | 原有规则 |
| Toyota Research Institute | Toyota Research Institute、TRI、Toyota Research Institute（TRI） | 人形方向重评（80→100） |
| Tsinghua University | Tsinghua University、清华大学、IIIS, Tsinghua、AIR, Tsinghua | 原有规则（补全别名） |
| TU Darmstadt | TU Darmstadt、达姆施塔特工业大学、TU Darmstadt（达姆施塔特工业大学）、Technische Universität Darmstadt、Technical University of Darmstadt、Technische Universitaet Darmstadt、hessian.AI | 人形方向重评（80→100） |
| UBTECH Robotics | UBTECH、优必选、UBTECH Robotics、优必选（UBTECH） | 原有规则 |
| Unitree Robotics | Unitree、宇树科技、宇树机器人、Unitree Robotics、宇树科技（Unitree）、Unitree Technology、杭州宇树科技 | 原有规则（补全别名） |
| University of California, Berkeley | University of California, Berkeley、University of California Berkeley、UC Berkeley、U.C. Berkeley、UCB、加州大学伯克利分校、UC Berkeley（加州大学伯克利分校） | 原有规则 |
| University of California, San Diego | University of California, San Diego、University of California San Diego、UC San Diego、UCSD、加州大学圣迭戈分校、UC San Diego（UCSD） | 人形方向重评（80→100） |
| University of Hong Kong | University of Hong Kong、香港大学、HKU、香港大学（HKU）、The University of Hong Kong | 人形方向重评（80→100） |
| University of Michigan | University of Michigan、密歇根大学、University of Michigan（密歇根大学）、UMich、University of Michigan, Ann Arbor、University of Michigan-Ann Arbor | 人形方向重评（80→100） |
| University of Pennsylvania | University of Pennsylvania、UPenn、宾夕法尼亚大学、University of Pennsylvania（宾夕法尼亚大学）、GRASP Laboratory、GRASP Lab | 人形方向重评（80→100） |
| University of Texas at Austin | University of Texas at Austin、UT Austin、德克萨斯大学奥斯汀分校、University of Texas at Austin（UT Austin）、UT-Austin、The University of Texas at Austin | 人形方向重评（80→100） |
| University of Tokyo | University of Tokyo、东京大学、University of Tokyo（东京大学）、The University of Tokyo、UTokyo、JSK Lab | 人形方向重评（80→100） |
| University of Washington | University of Washington、华盛顿大学、University of Washington（华盛顿大学）、UW Seattle、Paul G. Allen School | 人形方向重评（80→100） |
| Zhejiang University | Zhejiang University、浙江大学、ZJU | 原有规则（补全别名） |
| 千寻智能 | 千寻智能、Spirit AI、千寻智能（Spirit AI）、Spirit.AI、SpiritAI | 原有规则（补全别名） |
| 星动纪元 | 星动纪元、RobotEra、星动纪元（RobotEra）、Robot Era、Beijing Robot Era | 原有规则（补全别名） |
| 星海图 | 星海图、Galaxea、星海图（Galaxea）、Galaxea AI、Galaxea Dynamics | 原有规则（补全别名） |
| 自变量机器人 | 自变量机器人、X Square Robot、自变量机器人（X Square Robot）、X-Square Robot、X Square | 原有规则（补全别名） |
| 逐际动力 | 逐际动力、LimX Dynamics、逐际动力（LimX Dynamics）、LimX Dynamics Technology、LimX | 原有规则（补全别名） |

## A / 80 分（221 家）

| 机构 | 识别别名 | 来源 |
| --- | --- | --- |
| A*STAR | A*STAR、Agency for Science, Technology and Research、Agency for Science Technology and Research、新加坡科技研究局、Institute for Infocomm Research、I2R, A*STAR | 人形方向重评（60→80） |
| Aalto University | Aalto University、阿尔托大学、Aalto University（阿尔托大学） | 人形方向重评（60→80） |
| Agile Robots | Agile Robots | 原有规则 |
| AI² Robotics | AI² Robotics、AI^2 Robotics、AI2 Robotics、智平方、智平方（AI² Robotics） | 原有规则（补全别名） |
| Alibaba | Alibaba、Alibaba DAMO Academy、DAMO Academy、Alibaba Cloud、Alibaba Group、达摩院、阿里巴巴 | 人形方向新增 |
| Amazon（整名匹配） | Amazon、Amazon.com、Amazon Inc. | 人形方向新增 |
| Ant Group / Robbyant | Ant Group / Robbyant、Robbyant、Ant Group、Ant Group Company、蚂蚁灵波、蚂蚁集团 | 人形方向新增 |
| ANYbotics | ANYbotics | 原有规则 |
| Apple（整名匹配） | Apple、苹果公司、Apple Inc. | 原有规则（补全别名） |
| Apple Machine Learning Research | Apple Machine Learning Research、Apple AI/ML、Apple Robotics | 人形方向新增 |
| Arizona State University | Arizona State University、ASU | 人形方向新增 |
| Australian National University | Australian National University、The Australian National University、ANU、澳大利亚国立大学 | 人形方向新增 |
| Baidu | Baidu、Baidu Research、百度、百度研究院 | 人形方向新增 |
| Beihang University | Beihang University、北京航空航天大学、Beijing University of Aeronautics and Astronautics、BUAA、北航 | 原有规则 |
| Beijing Institute of Technology | Beijing Institute of Technology、北京理工大学 | 原有规则 |
| Beijing University of Technology | Beijing University of Technology、北京工业大学、BJUT | 人形方向新增 |
| Bielefeld University | Bielefeld University、Universität Bielefeld | 人形方向新增 |
| Boston University | Boston University | 人形方向新增 |
| Brown University | Brown University、布朗大学 | 人形方向新增 |
| Chalmers University of Technology | Chalmers University of Technology | 人形方向新增 |
| Charles University | Charles University、Charles University Prague | 人形方向新增 |
| China Telecom TeleAI | TeleAI、China Telecom、中国电信人工智能研究院 | 原有规则 |
| Chinese Academy of Sciences | Chinese Academy of Sciences、中国科学院 | 原有规则 |
| Chinese University of Hong Kong, Shenzhen | Chinese University of Hong Kong, Shenzhen、The Chinese University of Hong Kong, Shenzhen、Chinese University of Hong Kong (Shenzhen)、The Chinese University of Hong Kong (Shenzhen)、CUHK Shenzhen、CUHK-Shenzhen、CUHK (Shenzhen)、香港中文大学（深圳）、CUHK(SZ)、CUHK (SZ)、CUHK(Shenzhen)、CUHK, Shenzhen、香港中文大学深圳校区、香港中文大学 深圳校区、港中大（深圳）、Chinese University of Hong Kong,Shenzhen、The Chinese University of Hong Kong,Shenzhen、Chinese University of Hong Kong(Shenzhen)、The Chinese University of Hong Kong(Shenzhen)、CUHK,Shenzhen | 原有规则 |
| City University of Hong Kong | City University of Hong Kong、香港城市大学、CityUHK、CityU Hong Kong | 人形方向重评（60→80） |
| Clone Robotics | Clone Robotics | 人形方向新增 |
| CNRS / LAAS | CNRS / LAAS、CNRS、LAAS-CNRS、LAAS CNRS、Laboratoire d'Analyse et d'Architecture des Systèmes、Université de Toulouse、Artificial and Natural Intelligence Toulouse Institute、ANITI | 原有规则（补全别名） |
| Cornell University | Cornell University、康奈尔大学、Cornell University（康奈尔大学） | 原有规则 |
| Covariant | Covariant | 原有规则 |
| CSIRO | CSIRO、CSIRO Data61、Data61 | 人形方向新增 |
| Czech Technical University in Prague | Czech Technical University in Prague、CTU Prague、Czech Technical University | 人形方向新增 |
| DexForce / 跨维智能 | DexForce / 跨维智能、DexForce、跨维智能 | 人形方向新增 |
| Dexterity AI | Dexterity AI | 原有规则 |
| DFKI | DFKI、German Research Center for Artificial Intelligence、German Research Center for AI、Deutsches Forschungszentrum für Künstliche Intelligenz、Robotics Innovation Center, DFKI | 人形方向新增 |
| Disney Research | Disney Research、迪士尼研究院 | 原有规则 |
| Duke University | Duke University、杜克大学 | 人形方向新增 |
| Dyna Robotics | Dyna Robotics | 人形方向重评（60→80） |
| Eastern Institute of Technology | Eastern Institute of Technology、Eastern Institute of Technology, Ningbo、宁波东方理工大学 | 人形方向新增 |
| Field AI | Field AI、FieldAI | 原有规则（补全别名） |
| Fourier Intelligence | Fourier Intelligence、Fourier Robotics、傅利叶智能、Fourier、傅利叶智能（Fourier）、傅利叶机器人 | 原有规则（补全别名） |
| Franka Robotics | Franka Robotics | 原有规则 |
| Fraunhofer IPA | Fraunhofer IPA、Fraunhofer Institute for Manufacturing Engineering and Automation、Fraunhofer Institute for Manufacturing Engineering and Automation IPA、Fraunhofer-Institut für Produktionstechnik und Automatisierung | 原有规则 |
| Fudan University | Fudan University、复旦大学 | 原有规则 |
| General Robotics | General Robotics | 人形方向新增 |
| Generalist AI | Generalist AI | 原有规则 |
| Genesis AI | Genesis AI | 人形方向重评（60→80） |
| Harbin Institute of Technology | Harbin Institute of Technology、哈尔滨工业大学、Harbin Institute of Technology, Shenzhen、HIT Shenzhen | 原有规则（补全别名） |
| Harvard University | Harvard University、哈佛大学、Harvard SEAS、Harvard John A. Paulson、Kempner Institute、Kempner Institute for the Study of Natural and Artificial Intelligence | 人形方向重评（60→80） |
| Honda Research Institute | Honda Research Institute、Honda Research Institute Japan、Honda Research Institute Europe、Honda Research Institute USA | 人形方向新增 |
| Hong Kong Polytechnic University | Hong Kong Polytechnic University、香港理工大学、The Hong Kong Polytechnic University、PolyU | 原有规则 |
| Hong Kong University of Science and Technology (Guangzhou) | Hong Kong University of Science and Technology (Guangzhou)、The Hong Kong University of Science and Technology (Guangzhou)、Hong Kong University of Science and Technology, Guangzhou、HKUST Guangzhou、HKUST (Guangzhou)、HKUST-GZ、香港科技大学（广州）、HKUST(GZ)、HKUST (GZ)、HKUST(Guangzhou)、HKUST, Guangzhou、香港科技大学广州校区、香港科技大学 广州校区、香港科大（广州）、Hong Kong University of Science and Technology(Guangzhou)、The Hong Kong University of Science and Technology(Guangzhou)、Hong Kong University of Science and Technology,Guangzhou、HKUST,Guangzhou | 原有规则 |
| Huawei | Huawei、Huawei Technologies、Huawei Technologies Ltd.、Huawei Noah's Ark Lab、Noah's Ark Lab、华为、华为诺亚方舟实验室、Yinwang Intelligent Technology、Yingwang Intelligent Technology、引望智能 | 人形方向新增 |
| Huazhong University of Science and Technology | Huazhong University of Science and Technology、华中科技大学、HUST | 原有规则 |
| Hugging Face | Hugging Face、Hugging Face / LeRobot、HuggingFace | 原有规则 |
| Humanoid（整名匹配） | Humanoid | 原有规则 |
| Imperial College London | Imperial College London、帝国理工学院、帝国理工、Imperial College London（帝国理工） | 原有规则 |
| Indian Institute of Science | Indian Institute of Science、IISc、Indian Institute of Science（IISc） | 原有规则 |
| Indian Institute of Technology Bombay | IIT Bombay、Indian Institute of Technology Bombay | 原有规则 |
| Indian Institute of Technology Madras | IIT Madras、Indian Institute of Technology Madras | 原有规则 |
| Inria | Inria | 原有规则 |
| Institute of Science Tokyo | Institute of Science Tokyo、东京科学大学、Institute of Science Tokyo（东京科学大学）、Tokyo Institute of Technology、Tokyo Tech、东京工业大学 | 人形方向重评（60→80） |
| Intrinsic（整名匹配） | Intrinsic | 原有规则 |
| JD Explore Academy | JD Explore Academy、JD.com、京东探索研究院、京东 | 人形方向新增 |
| Johns Hopkins University | Johns Hopkins University、JHU、Johns Hopkins University（JHU） | 原有规则 |
| Karlsruhe Institute of Technology | Karlsruhe Institute of Technology、KIT、Karlsruhe Institute of Technology（KIT） | 原有规则 |
| Kinetix AI | Kinetix AI | 人形方向新增 |
| King's College London | King's College London | 人形方向重评（60→80） |
| Korea Institute of Machinery & Materials | Korea Institute of Machinery & Materials、Korea Institute of Machinery and Materials、KIMM | 人形方向新增 |
| Korea Institute of Science and Technology | Korea Institute of Science and Technology、KIST | 人形方向新增 |
| Korea University | Korea University、高丽大学 | 原有规则 |
| KRAFTON | KRAFTON | 人形方向新增 |
| KTH Royal Institute of Technology | KTH Royal Institute of Technology、瑞典皇家理工、KTH Royal Institute of Technology（瑞典皇家理工）、KTH | 原有规则 |
| Kyoto University | Kyoto University、京都大学、Kyoto University（京都大学） | 原有规则 |
| McGill University | McGill University | 原有规则 |
| Meituan | Meituan、美团 | 人形方向新增 |
| Mentee Robotics | Mentee Robotics | 原有规则 |
| Michigan State University | Michigan State University | 人形方向新增 |
| Microsoft Research | Microsoft Research、微软研究院 | 原有规则 |
| Mila | Mila、Mila - Quebec AI Institute、Mila - Quebec Artificial Intelligence Institute、Université de Montréal、University of Montreal | 人形方向新增 |
| MirrorMe / 镜识科技 | MirrorMe / 镜识科技、MirrorMe、镜识科技 | 人形方向新增 |
| Mohamed bin Zayed University of Artificial Intelligence | Mohamed bin Zayed University of Artificial Intelligence、MBZUAI、穆罕默德本扎耶德人工智能大学 | 原有规则 |
| Monash University | Monash University、莫纳什大学、Monash University（莫纳什大学） | 原有规则 |
| Nanjing University | Nanjing University、南京大学 | 原有规则 |
| Nankai University | Nankai University、南开大学 | 人形方向新增 |
| National Institute of Advanced Industrial Science and Technology | National Institute of Advanced Industrial Science and Technology、AIST、日本产业技术综合研究所、AIST（日本产业技术综合研究所） | 原有规则 |
| National Taiwan University | National Taiwan University、台湾大学、國立臺灣大學 | 人形方向新增 |
| National University of Defense Technology | National University of Defense Technology、国防科技大学、National University of Defence Technology、NUDT | 原有规则 |
| NEURA Robotics | NEURA Robotics | 原有规则 |
| Noitom Robotics | Noitom Robotics、Noitom、诺亦腾 | 人形方向新增 |
| North Carolina State University | North Carolina State University、NC State、NCSU | 人形方向新增 |
| Northeastern University | Northeastern University | 人形方向重评（60→80） |
| Northwestern Polytechnical University | Northwestern Polytechnical University、西北工业大学、Northwest Polytechnical University、NWPU | 人形方向重评（60→80） |
| Northwestern University | Northwestern University | 人形方向重评（60→80） |
| OPPO Research Institute | OPPO Research Institute、OPPO | 人形方向新增 |
| Oregon State University | Oregon State University | 人形方向新增 |
| PAL Robotics | PAL Robotics | 原有规则 |
| Peng Cheng Laboratory | Peng Cheng Laboratory、鹏城实验室、Pengcheng Laboratory | 原有规则 |
| Pennsylvania State University | Pennsylvania State University、Penn State、The Pennsylvania State University | 人形方向新增 |
| Phybot Technology | Phybot Technology、Phybot | 人形方向新增 |
| PNDbotics | PNDbotics、PND Robotics | 人形方向新增 |
| Politecnico di Milano | Politecnico di Milano、米兰理工、Politecnico di Milano（米兰理工） | 原有规则 |
| Pollen Robotics | Pollen Robotics | 原有规则 |
| Polytechnic University of Catalonia | Polytechnic University of Catalonia、Universitat Politècnica de Catalunya、Institut de Robòtica i Informàtica Industrial | 人形方向新增 |
| POSTECH | POSTECH、浦项工科大学、POSTECH（浦项工科大学） | 原有规则 |
| Princeton University | Princeton University、普林斯顿大学、Princeton University（普林斯顿大学） | 原有规则 |
| Purdue University | Purdue University | 人形方向重评（60→80） |
| Qualcomm AI Research | Qualcomm AI Research、Qualcomm | 人形方向新增 |
| Queensland University of Technology | Queensland University of Technology、QUT、Queensland University of Technology（QUT） | 原有规则 |
| Rainbow Robotics | Rainbow Robotics | 原有规则 |
| Renmin University of China | Renmin University of China、中国人民大学 | 原有规则 |
| Rice University | Rice University | 人形方向新增 |
| RIKEN | RIKEN、日本理化学研究所、理化学研究所、RIKEN（日本理化学研究所） | 原有规则 |
| RoboParty Lab | RoboParty Lab、RoboParty | 人形方向新增 |
| Robotics Institute Germany | Robotics Institute Germany、Robotics Institute Germany (RIG) | 人形方向新增 |
| RWTH Aachen University | RWTH Aachen University、亚琛工大、RWTH Aachen University（亚琛工大） | 原有规则 |
| Samsung Research | Samsung Research、Samsung Electronics、Samsung AI Center | 人形方向新增 |
| Sanctuary AI | Sanctuary AI | 原有规则 |
| Sapienza University of Rome | Sapienza University of Rome、罗马第一大学、Sapienza University of Rome（罗马第一大学） | 原有规则 |
| Scuola Superiore Sant'Anna | Scuola Superiore Sant'Anna、Sant'Anna School of Advanced Studies | 人形方向新增 |
| Seoul National University | Seoul National University、首尔大学、Seoul National University（首尔大学） | 原有规则 |
| Sereact | Sereact | 原有规则 |
| Shanghai Innovation Institute | Shanghai Innovation Institute、上海创智学院 | 人形方向新增 |
| ShanghaiTech University | ShanghaiTech University、上海科技大学、ShanghaiTech | 人形方向重评（60→80） |
| Shenyang Institute of Automation, Chinese Academy of Sciences | Shenyang Institute of Automation, Chinese Academy of Sciences、中国科学院沈阳自动化研究所、Shenyang Institute of Automation Chinese Academy of Sciences、Shenyang Institute of Automation、中科院沈阳自动化所 | 原有规则 |
| Shenzhen Institute of Artificial Intelligence and Robotics for Society | Shenzhen Institute of Artificial Intelligence and Robotics for Society、The Shenzhen Institute of Artificial Intelligence and Robotics for Society、AIRS, CUHK-Shenzhen、深圳市人工智能与机器人研究院 | 人形方向新增 |
| Shenzhen Institutes of Advanced Technology | Shenzhen Institutes of Advanced Technology、中国科学院深圳先进技术研究院、Shenzhen Institute of Advanced Technology、Shenzhen Institutes of Advanced Technology, Chinese Academy of Sciences、SIAT、中科院深圳先进院 | 原有规则 |
| Shenzhen University of Advanced Technology | Shenzhen University of Advanced Technology、SUAT、深圳理工大学 | 人形方向新增 |
| Singapore University of Technology and Design | Singapore University of Technology and Design、SUTD、Singapore University of Technology and Design（SUTD） | 原有规则 |
| Sony AI | Sony AI、Sony Group Corporation、Sony Research、Sony Corporation | 人形方向新增 |
| Sorbonne University | Sorbonne University、Sorbonne Université、ISIR, Sorbonne | 人形方向新增 |
| South China University of Technology | South China University of Technology、华南理工大学、SCUT | 人形方向新增 |
| Southeast University | Southeast University、东南大学 | 原有规则 |
| Southern University of Science and Technology | Southern University of Science and Technology、南方科技大学、SUSTech、南科大 | 原有规则 |
| Sun Yat-sen University | Sun Yat-sen University、中山大学、Sun Yat Sen University | 原有规则 |
| Sunday Robotics | Sunday Robotics | 人形方向重评（60→80） |
| Sungkyunkwan University | Sungkyunkwan University、SKKU | 人形方向新增 |
| Swiss-Mile | Swiss-Mile | 原有规则 |
| Technion – Israel Institute of Technology | Technion – Israel Institute of Technology、Technion - Israel Institute of Technology、Technion Israel Institute of Technology | 原有规则 |
| Tel Aviv University | Tel Aviv University | 原有规则 |
| The University of Osaka | The University of Osaka、大阪大学、University of Osaka、Osaka University、The University of Osaka（大阪大学） | 原有规则 |
| Tohoku University | Tohoku University、日本东北大学、東北大学 | 原有规则 |
| Tongji University | Tongji University、同济大学 | 原有规则 |
| TU Berlin | TU Berlin、柏林工业大学、TU Berlin（柏林工业大学）、Technische Universität Berlin、Technical University of Berlin | 人形方向重评（60→80） |
| TU Wien | TU Wien、Vienna University of Technology、Technische Universität Wien、维也纳工业大学 | 人形方向新增 |
| Ulsan National Institute of Science and Technology | Ulsan National Institute of Science and Technology、UNIST | 人形方向新增 |
| University College London | University College London、UCL、University College London（UCL） | 原有规则 |
| University of Alberta | University of Alberta、Alberta Machine Intelligence Institute、Amii | 人形方向重评（60→80） |
| University of Bonn | University of Bonn、波恩大学、University of Bonn（波恩大学） | 原有规则 |
| University of Bristol | University of Bristol、布里斯托大学、University of Bristol（布里斯托大学） | 原有规则 |
| University of British Columbia | University of British Columbia、UBC、University of British Columbia（UBC） | 原有规则 |
| University of California, Davis | University of California, Davis、UC Davis | 人形方向新增 |
| University of California, Irvine | University of California, Irvine、UC Irvine | 人形方向新增 |
| University of California, Los Angeles | University of California, Los Angeles、University of California Los Angeles、UCLA、加州大学洛杉矶分校、RoMeLa | 人形方向重评（60→80） |
| University of California, Santa Barbara | University of California, Santa Barbara、UC Santa Barbara、UCSB | 人形方向新增 |
| University of California, Santa Cruz | University of California, Santa Cruz、UC Santa Cruz、UCSC | 人形方向新增 |
| University of Cambridge | University of Cambridge、剑桥大学、University of Cambridge（剑桥大学） | 原有规则 |
| University of Colorado Boulder | University of Colorado Boulder、CU Boulder | 人形方向重评（60→80） |
| University of Edinburgh | University of Edinburgh、爱丁堡大学、University of Edinburgh（爱丁堡大学） | 原有规则 |
| University of Florida | University of Florida | 人形方向新增 |
| University of Freiburg | University of Freiburg、弗赖堡大学、University of Freiburg（弗赖堡大学） | 原有规则 |
| University of Glasgow | University of Glasgow、格拉斯哥大学 | 人形方向新增 |
| University of Hamburg | University of Hamburg、Universität Hamburg、TAMS, University of Hamburg | 人形方向新增 |
| University of Illinois Urbana-Champaign | University of Illinois Urbana-Champaign、University of Illinois at Urbana-Champaign、UIUC、伊利诺伊大学厄巴纳香槟分校、University of Illinois Urbana-Champaign（UIUC） | 原有规则 |
| University of Leeds | University of Leeds、利兹大学 | 人形方向新增 |
| University of Manchester | University of Manchester、曼彻斯特大学 | 人形方向新增 |
| University of Maryland | University of Maryland、UMD、University of Maryland（UMD） | 原有规则 |
| University of Massachusetts Amherst | University of Massachusetts Amherst、University of Massachusetts, Amherst、UMass Amherst | 原有规则 |
| University of Melbourne | University of Melbourne、The University of Melbourne、墨尔本大学 | 人形方向新增 |
| University of Minnesota | University of Minnesota | 人形方向新增 |
| University of New South Wales | UNSW Sydney、新南威尔士大学、UNSW Sydney（新南威尔士大学）、University of New South Wales、UNSW | 原有规则 |
| University of North Carolina at Chapel Hill | University of North Carolina at Chapel Hill、UNC Chapel Hill、University of North Carolina - Chapel Hill | 人形方向新增 |
| University of Notre Dame | University of Notre Dame、Notre Dame | 人形方向新增 |
| University of Oxford | University of Oxford、牛津大学、University of Oxford（牛津大学） | 原有规则 |
| University of Pisa | University of Pisa、Università di Pisa、Centro di Ricerca "Enrico Piaggio"、Centro di Ricerca “Enrico Piaggio”、Enrico Piaggio、比萨大学 | 人形方向新增 |
| University of Science and Technology Beijing | University of Science and Technology Beijing、北京科技大学、USTB | 人形方向新增 |
| University of Science and Technology of China | University of Science and Technology of China、USTC、中国科学技术大学 | 原有规则 |
| University of Sheffield | University of Sheffield、谢菲尔德大学 | 人形方向新增 |
| University of Southampton | University of Southampton | 人形方向新增 |
| University of Southern California | University of Southern California、USC、University of Southern California（USC） | 原有规则 |
| University of Stuttgart | University of Stuttgart、斯图加特大学、University of Stuttgart（斯图加特大学）、Universität Stuttgart | 人形方向重评（60→80） |
| University of Sydney | University of Sydney、悉尼大学、University of Sydney（悉尼大学） | 原有规则 |
| University of Texas at Dallas | University of Texas at Dallas、UT Dallas | 人形方向新增 |
| University of Toronto | University of Toronto、多伦多大学、University of Toronto（多伦多大学） | 原有规则 |
| University of Twente | University of Twente、特文特大学 | 人形方向新增 |
| University of Utah | University of Utah | 人形方向新增 |
| University of Waterloo | University of Waterloo | 原有规则 |
| University of Wisconsin-Madison | University of Wisconsin-Madison、University of Wisconsin, Madison、UW-Madison | 人形方向新增 |
| University of Zurich | University of Zurich、Universität Zürich、UZH、苏黎世大学 | 人形方向新增 |
| Université Paris-Saclay | Université Paris-Saclay、巴黎萨克雷大学、Université Paris-Saclay（巴黎萨克雷大学） | 原有规则 |
| Vector Institute | Vector Institute、Vector Institute for Artificial Intelligence | 人形方向新增 |
| VinMotion | VinMotion、VinDynamics | 人形方向新增 |
| Virginia Tech | Virginia Tech、Virginia Polytechnic Institute and State University | 人形方向新增 |
| Waseda University | Waseda University、早稻田大学、Waseda University（早稻田大学） | 原有规则 |
| Westlake University | Westlake University、西湖大学 | 原有规则 |
| Worcester Polytechnic Institute | Worcester Polytechnic Institute、WPI | 人形方向新增 |
| World Labs | World Labs | 人形方向重评（60→80） |
| Woven by Toyota | Woven by Toyota、Toyota Motor Corporation | 人形方向新增 |
| Xi'an Jiaotong University | Xi'an Jiaotong University、Xi’an Jiaotong University、西安交通大学、XJTU | 原有规则（补全别名） |
| Xiamen University | Xiamen University、厦门大学 | 人形方向新增 |
| Xiaomi Robotics | Xiaomi Robotics、Xiaomi、Xiaomi Robotics Lab、小米、小米机器人 | 人形方向新增 |
| Xidian University | Xidian University、西安电子科技大学、Xi'an University of Electronic Science and Technology | 人形方向新增 |
| Yale University | Yale University、耶鲁大学 | 人形方向新增 |
| Zhongguancun Academy | Zhongguancun Academy、Beijing Zhongguancun Academy、中关村学院、北京中关村学院 | 人形方向新增 |
| 乐聚机器人 | 乐聚机器人、Leju、乐聚机器人（Leju）、Leju Robotics、Leju Robot | 原有规则（补全别名） |
| 云深处科技 | 云深处科技、DEEP Robotics、云深处科技（DEEP Robotics）、DeepRobotics、Deep Robotics | 原有规则（补全别名） |
| 众擎机器人 | 众擎机器人、EngineAI、众擎机器人（EngineAI）、EngineAI Robotics | 原有规则（补全别名） |
| 光轮智能 | 光轮智能、Lightwheel AI、光轮智能（Lightwheel AI） | 原有规则 |
| 加速进化 | 加速进化、Booster Robotics、加速进化（Booster Robotics） | 原有规则（补全别名） |
| 北京星源智 | 北京星源智 | 原有规则 |
| 原力灵机 | 原力灵机、Dexmal、原力灵机（Dexmal） | 原有规则 |
| 国家地方共建人形机器人创新中心（上海） | 国家地方共建人形机器人创新中心（上海）、国家地方共建人形机器人创新中心、Humanoid Robot (Shanghai) Co., Ltd.、National and Local Co-Built Humanoid Robotics Innovation Center、National and Local Co-built Humanoid Robot Innovation Center、OpenLoong | 原有规则（补全别名） |
| 它石智航 | 它石智航、TARS、它石智航（TARS） | 原有规则 |
| 小鹏机器人 | 小鹏机器人、XPENG Robotics、小鹏机器人（XPENG Robotics）、XPeng Robotics、XPENG、小鹏汽车 | 人形方向重评（60→80） |
| 开普勒机器人 | 开普勒机器人、Kepler、开普勒机器人（Kepler） | 原有规则 |
| 星尘智能 | 星尘智能、Astribot、星尘智能（Astribot） | 原有规则（补全别名） |
| 松延动力 | 松延动力、Noetix、松延动力（Noetix）、Noetix Robotics | 原有规则（补全别名） |
| 极佳视界 | 极佳视界、GigaAI、极佳视界（GigaAI） | 原有规则 |
| 浙江人形机器人创新中心 | 浙江人形机器人创新中心、Zhejiang Humanoid Robot Innovation Center、Zhejiang Humanoid Robotics Innovation Center | 原有规则（补全别名） |
| 灵初智能 | 灵初智能、PsiBot、灵初智能（PsiBot） | 原有规则 |
| 穹彻智能 | 穹彻智能、Noematrix、穹彻智能（Noematrix） | 原有规则 |
| 魔法原子 | 魔法原子、MagicLab、魔法原子（MagicLab）、Magiclab Robotics、MagicLab Robotics | 人形方向重评（60→80） |

## B / 60 分（46 家）

| 机构 | 识别别名 | 来源 |
| --- | --- | --- |
| Beijing Jiaotong University | Beijing Jiaotong University、北京交通大学 | 人形方向新增 |
| Beijing University of Posts and Telecommunications | Beijing University of Posts and Telecommunications、北京邮电大学、BUPT | 原有规则 |
| Daegu Gyeongbuk Institute of Science and Technology | DGIST、Daegu Gyeongbuk Institute of Science and Technology | 原有规则 |
| Dalian University of Technology | Dalian University of Technology、大连理工大学 | 原有规则 |
| Eindhoven University of Technology | Eindhoven University of Technology | 原有规则 |
| Engineered Arts | Engineered Arts | 原有规则 |
| Flexion（整名匹配） | Flexion | 原有规则 |
| Generative Bionics | Generative Bionics | 原有规则 |
| Hanyang University | Hanyang University、汉阳大学、Hanyang University（汉阳大学） | 原有规则 |
| Hexagon Robotics | Hexagon Robotics | 原有规则 |
| Hunan University | Hunan University、湖南大学 | 原有规则 |
| Indian Institute of Technology Delhi | IIT Delhi、Indian Institute of Technology Delhi | 原有规则 |
| Indian Institute of Technology Kharagpur | Indian Institute of Technology Kharagpur、IIT Kharagpur | 人形方向新增 |
| Institute of Computing Technology, Chinese Academy of Sciences | Institute of Computing Technology, Chinese Academy of Sciences、中国科学院计算技术研究所、Institute of Computing Technology Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Computing Technology、Chinese Academy of Sciences Institute of Computing Technology、ICT, CAS、ICT CAS、中科院计算所、Institute of Computing Technology, CAS、Institute of Computing Technology (CAS)、Institute of Computing Technology,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Computing Technology、ICT,CAS、Institute of Computing Technology,CAS、Institute of Computing Technology(CAS) | 原有规则 |
| Institute of Software, Chinese Academy of Sciences | Institute of Software, Chinese Academy of Sciences、中国科学院软件研究所、Institute of Software Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Software、Chinese Academy of Sciences Institute of Software、ISCAS、中科院软件所、Institute of Software, CAS、Institute of Software (CAS)、Institute of Software,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Software、Institute of Software,CAS、Institute of Software(CAS) | 原有规则 |
| International Institute of Information Technology, Hyderabad | International Institute of Information Technology, Hyderabad、IIIT Hyderabad | 人形方向新增 |
| Japan Advanced Institute of Science and Technology | Japan Advanced Institute of Science and Technology、JAIST | 人形方向新增 |
| Mbodi AI | Mbodi AI | 原有规则 |
| Nagoya University | Nagoya University、名古屋大学、Nagoya University（名古屋大学） | 原有规则 |
| Northeastern University (China) | Northeastern University (China)、Northeastern University, China、Northeastern University, Shenyang、东北大学 | 原有规则 |
| Norwegian University of Science and Technology | NTNU、挪威科技大学、NTNU（挪威科技大学）、Norwegian University of Science and Technology | 原有规则 |
| Ohio State University | Ohio State University | 原有规则 |
| Ritsumeikan University | Ritsumeikan University | 人形方向新增 |
| ROBOTIS | ROBOTIS | 原有规则 |
| Shandong University | Shandong University、山东大学 | 原有规则 |
| Shenzhen University | Shenzhen University、深圳大学 | 原有规则 |
| Texas A&M University | Texas A&M University | 原有规则 |
| Tianjin University | Tianjin University、天津大学 | 原有规则 |
| ugo（整名匹配） | ugo | 原有规则 |
| University of Birmingham | University of Birmingham、伯明翰大学、University of Birmingham（伯明翰大学） | 原有规则 |
| University of Electronic Science and Technology of China | University of Electronic Science and Technology of China、电子科技大学、UESTC | 原有规则 |
| University of Macau | University of Macau、澳门大学 | 人形方向新增 |
| University of Nevada, Reno | University of Nevada, Reno、University of Nevada Reno、内华达大学里诺分校 | 原有规则 |
| Université Grenoble Alpes | Université Grenoble Alpes、格勒诺布尔-阿尔卑斯大学、Université Grenoble Alpes（格勒诺布尔-阿尔卑斯大学） | 原有规则 |
| Wandercraft | Wandercraft | 原有规则 |
| Weave Robotics | Weave Robotics | 原有规则 |
| Wuhan University | Wuhan University、武汉大学 | 原有规则 |
| Yonsei University | Yonsei University、延世大学、Yonsei University（延世大学） | 原有规则 |
| 上海机器人产业技术研究院 | 上海机器人产业技术研究院 | 原有规则 |
| 奇瑞墨甲机器人 | 奇瑞墨甲机器人、AiMOGA、奇瑞墨甲机器人（AiMOGA） | 原有规则 |
| 拓元智慧 | 拓元智慧 | 原有规则 |
| 擎朗智能 | 擎朗智能、KEENON、擎朗智能（KEENON） | 原有规则 |
| 无界动力 | 无界动力 | 原有规则 |
| 普渡机器人 | 普渡机器人、Pudu、普渡机器人（Pudu） | 原有规则 |
| 西湖机器人 | 西湖机器人 | 原有规则 |
| 越疆机器人 | 越疆机器人、DOBOT、越疆机器人（DOBOT） | 原有规则 |
