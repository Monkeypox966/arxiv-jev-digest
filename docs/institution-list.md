# 当前人工机构名单

共 **345 家**：S / 100 分 **70 家**、A / 80 分 **228 家**、B / 60 分 **47 家**。分值是面向人形机器人跟踪、柔顺控制与人形操作（manipulation）方向的阅读偏好，人工名单优先于辅助评估；自动评估封顶于 A 档（`assessment_max_score = 0.80`），S 档严格保留给人工精选名单。

## 2026-12-07 实测校准说明

- 补全 12/03–12/04 实测暴露的别名与机构：新增 `Humanoid Robotics (Shanghai) Co., Ltd.`、`Institute of Computing Technology (ICT), Chinese Academy of Sciences`、`University of Virginia`、`University of Amsterdam`、`ETRI`、`Idiap Research Institute`、`ATR`、`Technology Innovation Institute`、`DEVCOM Army Research Laboratory`、`New Jersey Institute of Technology`（修正自动学习误升 S 档问题）。
- `normalize()` 新增空格 `&` 折叠为 `and`（保留 `Texas A&M` 等紧凑写法），修复 `Huazhong University of Science & Technology` 等漏匹配。
- 论文一旦命中 S 档（`1.0`）人工机构即跳过其余合作单位的自动官网评估，并跳过无母机构信息的纯院系/实验室片段。

## S / 100 分（70 家）

| 机构 | 识别别名 |
| --- | --- |
| 1X Technologies | 1X Technologies、1X Robotics |
| Agibot / 智元机器人 | Agibot、智元机器人、Agibot / 智元机器人、智元机器人（AgiBot）、AgiBot、AgiBot Research |
| Agility Robotics | Agility Robotics |
| Allen Institute for AI | Allen Institute for AI、Ai2、Allen Institute for AI（Ai2）、Allen Institute for Artificial Intelligence |
| Amazon FAR | Amazon FAR、Amazon FAR (Frontier AI & Robotics)、Amazon Frontier AI & Robotics、Frontier AI & Robotics、Amazon Robotics、Amazon Science |
| Apptronik | Apptronik |
| Beijing Academy of Artificial Intelligence | Beijing Academy of Artificial Intelligence、北京智源人工智能研究院、BAAI、北京智源人工智能研究院（BAAI） |
| Beijing Innovation Center of Humanoid Robotics | Beijing Innovation Center of Humanoid Robotics、北京人形机器人创新中心、Beijing Innovation Center of Humanoid Robots、X-Humanoid、Beijing Humanoid Robot Innovation Center、天工机器人 |
| Beijing Institute for General Artificial Intelligence | Beijing Institute for General Artificial Intelligence、BIGAI、State Key Laboratory of General Artificial Intelligence, BIGAI、State Key Laboratory of General Artificial Intelligence、State Key Lab of General AI、北京通用人工智能研究院 |
| Boston Dynamics | Boston Dynamics、波士顿动力 |
| ByteDance Seed | ByteDance Seed、ByteDance Research、ByteDance、字节跳动、字节跳动Seed |
| California Institute of Technology | California Institute of Technology、Caltech、加州理工学院、加州理工、Caltech（加州理工） |
| Carnegie Mellon University | Carnegie Mellon University、Carnegie Mellon、CMU、卡内基梅隆大学、Carnegie Mellon University（CMU） |
| Chinese University of Hong Kong | Chinese University of Hong Kong、CUHK、香港中文大学、香港中文大学（CUHK） |
| Columbia University | Columbia University、哥伦比亚大学、Columbia University（哥伦比亚大学） |
| Delft University of Technology | Delft University of Technology、TU Delft、代尔夫特理工大学、代尔夫特理工、TU Delft（代尔夫特理工）、Delft Center for Systems and Control |
| EPFL | EPFL、École polytechnique fédérale de Lausanne、洛桑联邦理工学院、洛桑联邦理工、EPFL（洛桑联邦理工）、Ecole Polytechnique Federale de Lausanne、Swiss Federal Institute of Technology Lausanne、LASA, EPFL |
| ETH Zurich | ETH Zurich、ETH Zürich、Swiss Federal Institute of Technology Zurich、苏黎世联邦理工学院、苏黎世联邦理工、ETH Zurich（苏黎世联邦理工） |
| Figure AI（整名匹配） | Figure AI、Figure Robotics、Figure, Inc.、Figure Inc.、Figure |
| Galbot / 银河通用 | Galbot、Galaxy General Robotics、银河通用、Galbot / 银河通用、银河通用（Galbot）、Beijing Galbot、Galbot Robotics |
| Georgia Institute of Technology | Georgia Institute of Technology、Georgia Tech、佐治亚理工学院、佐治亚理工、Georgia Tech（佐治亚理工）、Georgia Inst. of Technology、Georgia Inst of Technology、GaTech |
| German Aerospace Center | German Aerospace Center、DLR、German Aerospace Center（DLR）、Deutsches Zentrum für Luft- und Raumfahrt |
| Google（整名匹配） | Google、Google LLC、Google Inc. |
| Google DeepMind | Google DeepMind、Google Robotics、DeepMind、Google Research、Google Brain |
| Hong Kong University of Science and Technology | Hong Kong University of Science and Technology、HKUST、香港科技大学、香港科技大学（HKUST） |
| Horizon Robotics | Horizon Robotics、地平线、D-Robotics、地瓜机器人、Horizon Robotics Inc. |
| IHMC | IHMC、Institute for Human and Machine Cognition、Florida Institute for Human and Machine Cognition、IHMC Robotics |
| Institute of Automation, Chinese Academy of Sciences | Institute of Automation, Chinese Academy of Sciences、中国科学院自动化研究所、Institute of Automation Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Automation、Chinese Academy of Sciences Institute of Automation、CAS Institute of Automation、CASIA、中科院自动化所、Institute of Automation, CAS、Institute of Automation (CAS)、Institute of Automation,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Automation、Institute of Automation,CAS、Institute of Automation(CAS) |
| Italian Institute of Technology | Italian Institute of Technology、Italian Institute of Technology（IIT）、Istituto Italiano di Tecnologia、IIT Genoa、IIT Genova、Italian Institute of Technology (IIT)、Istituto Italiano di Tecnologia (IIT) |
| KAIST | KAIST、Korea Advanced Institute of Science and Technology、韩国科学技术院、KAIST（韩国科学技术院） |
| Massachusetts Institute of Technology | Massachusetts Institute of Technology、MIT、麻省理工学院、MIT（麻省理工学院） |
| Max Planck Institute for Intelligent Systems | Max Planck Institute for Intelligent Systems、MPI-IS、MPI for Intelligent Systems |
| Meta（整名匹配） | Meta、Meta Inc.、Meta Platforms, Inc. |
| Meta AI | Meta AI、Meta Reality Labs、FAIR, Meta、Meta Platforms、Facebook AI Research、Meta FAIR、Meta AI（FAIR）、Meta Robotics、FAIR, Meta AI |
| Nanyang Technological University | Nanyang Technological University、南洋理工大学、NTU、Nanyang Technological University（NTU） |
| National University of Singapore | National University of Singapore、新加坡国立大学、NUS、National University of Singapore（NUS） |
| New York University | New York University、NYU、纽约大学、New York University（NYU） |
| NVIDIA | NVIDIA、英伟达、NVIDIA GEAR / Research、NVIDIA GEAR、NVIDIA Research、NVIDIA Robotics、NVIDIA Corporation |
| OpenAI | OpenAI、OpenAI Robotics |
| Peking University | Peking University、北京大学、PKU、CFCS, Peking University |
| Physical Intelligence（整名匹配） | Physical Intelligence、Physical Intelligence Inc.、Physical Intelligence, Inc.、Physical Intelligence（π）、Physical Intelligence (PI) |
| Robotics and AI Institute | Robotics and AI Institute、Robotics & AI Institute、The Robotics and AI Institute、RAI Institute、Robotics & AI Institute（RAI）、Robotics and Artificial Intelligence Institute、Boston Dynamics AI Institute、BD AI Institute、The AI Institute |
| Shanghai Artificial Intelligence Laboratory | Shanghai Artificial Intelligence Laboratory、上海人工智能实验室、Shanghai AI Laboratory、Shanghai AI Lab、PJLab、浦江实验室 |
| Shanghai Jiao Tong University | Shanghai Jiao Tong University、Shanghai Jiaotong University、SJTU、上海交通大学 |
| Shanghai Qi Zhi Institute | Shanghai Qi Zhi Institute、Shanghai Qizhi Institute、上海期智研究院 |
| Simon Fraser University | Simon Fraser University、SFU |
| Skild AI | Skild AI |
| Stanford University | Stanford University、Stanford、斯坦福大学、斯坦福、Stanford University（斯坦福） |
| Technical University of Munich | Technical University of Munich、Technische Universität München、慕尼黑工业大学、TUM、Technical University of Munich（TUM） |
| Tencent Robotics X | Tencent Robotics X、Robotics X、腾讯 Robotics X、腾讯机器人实验室、Tencent AI Lab、Tencent |
| Tesla | Tesla、Tesla / Optimus、Tesla, Inc.、Tesla Inc.、Tesla Optimus |
| Toyota Research Institute | Toyota Research Institute、TRI、Toyota Research Institute（TRI） |
| Tsinghua University | Tsinghua University、清华大学、IIIS, Tsinghua、AIR, Tsinghua |
| TU Darmstadt | TU Darmstadt、达姆施塔特工业大学、TU Darmstadt（达姆施塔特工业大学）、Technische Universität Darmstadt、Technical University of Darmstadt、Technische Universitaet Darmstadt、hessian.AI |
| UBTECH Robotics | UBTECH、优必选、UBTECH Robotics、优必选（UBTECH） |
| Unitree Robotics | Unitree、宇树科技、宇树机器人、Unitree Robotics、宇树科技（Unitree）、Unitree Technology、杭州宇树科技 |
| University of California, Berkeley | University of California, Berkeley、University of California Berkeley、UC Berkeley、U.C. Berkeley、UCB、加州大学伯克利分校、UC Berkeley（加州大学伯克利分校） |
| University of California, San Diego | University of California, San Diego、University of California San Diego、UC San Diego、UCSD、加州大学圣迭戈分校、UC San Diego（UCSD） |
| University of Hong Kong | University of Hong Kong、香港大学、HKU、香港大学（HKU）、The University of Hong Kong |
| University of Michigan | University of Michigan、密歇根大学、University of Michigan（密歇根大学）、UMich、University of Michigan, Ann Arbor、University of Michigan-Ann Arbor |
| University of Pennsylvania | University of Pennsylvania、UPenn、宾夕法尼亚大学、University of Pennsylvania（宾夕法尼亚大学）、GRASP Laboratory、GRASP Lab |
| University of Texas at Austin | University of Texas at Austin、UT Austin、德克萨斯大学奥斯汀分校、University of Texas at Austin（UT Austin）、UT-Austin、The University of Texas at Austin |
| University of Tokyo | University of Tokyo、东京大学、University of Tokyo（东京大学）、The University of Tokyo、UTokyo、JSK Lab |
| University of Washington | University of Washington、华盛顿大学、University of Washington（华盛顿大学）、UW Seattle、Paul G. Allen School |
| Zhejiang University | Zhejiang University、浙江大学、ZJU |
| 千寻智能 | 千寻智能、Spirit AI、千寻智能（Spirit AI）、Spirit.AI、SpiritAI |
| 星动纪元 | 星动纪元、RobotEra、星动纪元（RobotEra）、Robot Era、Beijing Robot Era |
| 星海图 | 星海图、Galaxea、星海图（Galaxea）、Galaxea AI、Galaxea Dynamics |
| 自变量机器人 | 自变量机器人、X Square Robot、自变量机器人（X Square Robot）、X-Square Robot、X Square |
| 逐际动力 | 逐际动力、LimX Dynamics、逐际动力（LimX Dynamics）、LimX Dynamics Technology、LimX |

## A / 80 分（228 家）

| 机构 | 识别别名 |
| --- | --- |
| A*STAR | A*STAR、Agency for Science, Technology and Research、Agency for Science Technology and Research、新加坡科技研究局、Institute for Infocomm Research、I2R, A*STAR |
| Aalto University | Aalto University、阿尔托大学、Aalto University（阿尔托大学） |
| Advanced Telecommunications Research Institute International | Advanced Telecommunications Research Institute International、ATR, Japan |
| Agile Robots | Agile Robots |
| AI² Robotics | AI² Robotics、AI^2 Robotics、AI2 Robotics、智平方、智平方（AI² Robotics） |
| Alibaba | Alibaba、Alibaba DAMO Academy、DAMO Academy、Alibaba Cloud、Alibaba Group、达摩院、阿里巴巴 |
| Amazon（整名匹配） | Amazon、Amazon.com、Amazon Inc. |
| Ant Group / Robbyant | Ant Group / Robbyant、Robbyant、Ant Group、Ant Group Company、蚂蚁灵波、蚂蚁集团 |
| ANYbotics | ANYbotics |
| Apple（整名匹配） | Apple、苹果公司、Apple Inc. |
| Apple Machine Learning Research | Apple Machine Learning Research、Apple AI/ML、Apple Robotics |
| Arizona State University | Arizona State University、ASU |
| Australian National University | Australian National University、The Australian National University、ANU、澳大利亚国立大学 |
| Baidu | Baidu、Baidu Research、百度、百度研究院 |
| Beihang University | Beihang University、北京航空航天大学、Beijing University of Aeronautics and Astronautics、BUAA、北航 |
| Beijing Institute of Technology | Beijing Institute of Technology、北京理工大学 |
| Beijing University of Technology | Beijing University of Technology、北京工业大学、BJUT |
| Bielefeld University | Bielefeld University、Universität Bielefeld |
| Boston University | Boston University |
| Brown University | Brown University、布朗大学 |
| Chalmers University of Technology | Chalmers University of Technology |
| Charles University | Charles University、Charles University Prague |
| China Telecom TeleAI | TeleAI、China Telecom、中国电信人工智能研究院 |
| Chinese Academy of Sciences | Chinese Academy of Sciences、中国科学院 |
| Chinese University of Hong Kong, Shenzhen | Chinese University of Hong Kong, Shenzhen、The Chinese University of Hong Kong, Shenzhen、Chinese University of Hong Kong (Shenzhen)、The Chinese University of Hong Kong (Shenzhen)、CUHK Shenzhen、CUHK-Shenzhen、CUHK (Shenzhen)、香港中文大学（深圳）、CUHK(SZ)、CUHK (SZ)、CUHK(Shenzhen)、CUHK, Shenzhen、香港中文大学深圳校区、香港中文大学 深圳校区、港中大（深圳）、Chinese University of Hong Kong,Shenzhen、The Chinese University of Hong Kong,Shenzhen、Chinese University of Hong Kong(Shenzhen)、The Chinese University of Hong Kong(Shenzhen)、CUHK,Shenzhen |
| City University of Hong Kong | City University of Hong Kong、香港城市大学、CityUHK、CityU Hong Kong |
| Clone Robotics | Clone Robotics |
| CNRS / LAAS | CNRS / LAAS、CNRS、LAAS-CNRS、LAAS CNRS、Laboratoire d'Analyse et d'Architecture des Systèmes、Université de Toulouse、Artificial and Natural Intelligence Toulouse Institute、ANITI |
| Cornell University | Cornell University、康奈尔大学、Cornell University（康奈尔大学） |
| Covariant | Covariant |
| CSIRO | CSIRO、CSIRO Data61、Data61 |
| Czech Technical University in Prague | Czech Technical University in Prague、CTU Prague、Czech Technical University |
| DEVCOM Army Research Laboratory | DEVCOM Army Research Laboratory、U.S. Army Research Laboratory、Army Research Laboratory |
| DexForce / 跨维智能 | DexForce / 跨维智能、DexForce、跨维智能 |
| Dexterity AI | Dexterity AI |
| DFKI | DFKI、German Research Center for Artificial Intelligence、German Research Center for AI、Deutsches Forschungszentrum für Künstliche Intelligenz、Robotics Innovation Center, DFKI |
| Disney Research | Disney Research、迪士尼研究院 |
| Duke University | Duke University、杜克大学 |
| Dyna Robotics | Dyna Robotics |
| Eastern Institute of Technology | Eastern Institute of Technology、Eastern Institute of Technology, Ningbo、宁波东方理工大学 |
| Electronics and Telecommunications Research Institute | Electronics and Telecommunications Research Institute、ETRI |
| Field AI | Field AI、FieldAI |
| Fourier Intelligence | Fourier Intelligence、Fourier Robotics、傅利叶智能、Fourier、傅利叶智能（Fourier）、傅利叶机器人 |
| Franka Robotics | Franka Robotics |
| Fraunhofer IPA | Fraunhofer IPA、Fraunhofer Institute for Manufacturing Engineering and Automation、Fraunhofer Institute for Manufacturing Engineering and Automation IPA、Fraunhofer-Institut für Produktionstechnik und Automatisierung |
| Fudan University | Fudan University、复旦大学 |
| General Robotics | General Robotics |
| Generalist AI | Generalist AI |
| Genesis AI | Genesis AI |
| Harbin Institute of Technology | Harbin Institute of Technology、哈尔滨工业大学、Harbin Institute of Technology, Shenzhen、HIT Shenzhen |
| Harvard University | Harvard University、哈佛大学、Harvard SEAS、Harvard John A. Paulson、Kempner Institute、Kempner Institute for the Study of Natural and Artificial Intelligence |
| Honda Research Institute | Honda Research Institute、Honda Research Institute Japan、Honda Research Institute Europe、Honda Research Institute USA |
| Hong Kong Polytechnic University | Hong Kong Polytechnic University、香港理工大学、The Hong Kong Polytechnic University、PolyU |
| Hong Kong University of Science and Technology (Guangzhou) | Hong Kong University of Science and Technology (Guangzhou)、The Hong Kong University of Science and Technology (Guangzhou)、Hong Kong University of Science and Technology, Guangzhou、HKUST Guangzhou、HKUST (Guangzhou)、HKUST-GZ、香港科技大学（广州）、HKUST(GZ)、HKUST (GZ)、HKUST(Guangzhou)、HKUST, Guangzhou、香港科技大学广州校区、香港科技大学 广州校区、香港科大（广州）、Hong Kong University of Science and Technology(Guangzhou)、The Hong Kong University of Science and Technology(Guangzhou)、Hong Kong University of Science and Technology,Guangzhou、HKUST,Guangzhou |
| Huawei | Huawei、Huawei Technologies、Huawei Technologies Ltd.、Huawei Noah's Ark Lab、Noah's Ark Lab、华为、华为诺亚方舟实验室、Yinwang Intelligent Technology、Yingwang Intelligent Technology、引望智能 |
| Huazhong University of Science and Technology | Huazhong University of Science and Technology、华中科技大学、HUST |
| Hugging Face | Hugging Face、Hugging Face / LeRobot、HuggingFace |
| Humanoid（整名匹配） | Humanoid |
| Idiap Research Institute | Idiap Research Institute、Idiap |
| Imperial College London | Imperial College London、帝国理工学院、帝国理工、Imperial College London（帝国理工） |
| Indian Institute of Science | Indian Institute of Science、IISc、Indian Institute of Science（IISc） |
| Indian Institute of Technology Bombay | IIT Bombay、Indian Institute of Technology Bombay |
| Indian Institute of Technology Madras | IIT Madras、Indian Institute of Technology Madras |
| Inria | Inria |
| Institute of Science Tokyo | Institute of Science Tokyo、东京科学大学、Institute of Science Tokyo（东京科学大学）、Tokyo Institute of Technology、Tokyo Tech、东京工业大学 |
| Intrinsic（整名匹配） | Intrinsic |
| JD Explore Academy | JD Explore Academy、JD.com、京东探索研究院、京东 |
| Johns Hopkins University | Johns Hopkins University、JHU、Johns Hopkins University（JHU） |
| Karlsruhe Institute of Technology | Karlsruhe Institute of Technology、KIT、Karlsruhe Institute of Technology（KIT） |
| Kinetix AI | Kinetix AI |
| King's College London | King's College London |
| Korea Institute of Machinery & Materials | Korea Institute of Machinery & Materials、Korea Institute of Machinery and Materials、KIMM |
| Korea Institute of Science and Technology | Korea Institute of Science and Technology、KIST |
| Korea University | Korea University、高丽大学 |
| KRAFTON | KRAFTON |
| KTH Royal Institute of Technology | KTH Royal Institute of Technology、瑞典皇家理工、KTH Royal Institute of Technology（瑞典皇家理工）、KTH |
| Kyoto University | Kyoto University、京都大学、Kyoto University（京都大学） |
| McGill University | McGill University |
| Meituan | Meituan、美团 |
| Mentee Robotics | Mentee Robotics |
| Michigan State University | Michigan State University |
| Microsoft Research | Microsoft Research、微软研究院 |
| Mila | Mila、Mila - Quebec AI Institute、Mila - Quebec Artificial Intelligence Institute、Université de Montréal、University of Montreal |
| MirrorMe / 镜识科技 | MirrorMe / 镜识科技、MirrorMe、镜识科技 |
| Mohamed bin Zayed University of Artificial Intelligence | Mohamed bin Zayed University of Artificial Intelligence、MBZUAI、穆罕默德本扎耶德人工智能大学 |
| Monash University | Monash University、莫纳什大学、Monash University（莫纳什大学） |
| Nanjing University | Nanjing University、南京大学 |
| Nankai University | Nankai University、南开大学 |
| National Institute of Advanced Industrial Science and Technology | National Institute of Advanced Industrial Science and Technology、AIST、日本产业技术综合研究所、AIST（日本产业技术综合研究所） |
| National Taiwan University | National Taiwan University、台湾大学、國立臺灣大學 |
| National University of Defense Technology | National University of Defense Technology、国防科技大学、National University of Defence Technology、NUDT |
| NEURA Robotics | NEURA Robotics |
| Noitom Robotics | Noitom Robotics、Noitom、诺亦腾 |
| North Carolina State University | North Carolina State University、NC State、NCSU |
| Northeastern University | Northeastern University |
| Northwestern Polytechnical University | Northwestern Polytechnical University、西北工业大学、Northwest Polytechnical University、NWPU |
| Northwestern University | Northwestern University |
| OPPO Research Institute | OPPO Research Institute、OPPO |
| Oregon State University | Oregon State University |
| PAL Robotics | PAL Robotics |
| Peng Cheng Laboratory | Peng Cheng Laboratory、鹏城实验室、Pengcheng Laboratory |
| Pennsylvania State University | Pennsylvania State University、Penn State、The Pennsylvania State University |
| Phybot Technology | Phybot Technology、Phybot |
| PNDbotics | PNDbotics、PND Robotics |
| Politecnico di Milano | Politecnico di Milano、米兰理工、Politecnico di Milano（米兰理工） |
| Pollen Robotics | Pollen Robotics |
| Polytechnic University of Catalonia | Polytechnic University of Catalonia、Universitat Politècnica de Catalunya、Institut de Robòtica i Informàtica Industrial |
| POSTECH | POSTECH、浦项工科大学、POSTECH（浦项工科大学） |
| Princeton University | Princeton University、普林斯顿大学、Princeton University（普林斯顿大学） |
| Purdue University | Purdue University |
| Qualcomm AI Research | Qualcomm AI Research、Qualcomm |
| Queensland University of Technology | Queensland University of Technology、QUT、Queensland University of Technology（QUT） |
| Rainbow Robotics | Rainbow Robotics |
| Renmin University of China | Renmin University of China、中国人民大学 |
| Rice University | Rice University |
| RIKEN | RIKEN、日本理化学研究所、理化学研究所、RIKEN（日本理化学研究所） |
| RoboParty Lab | RoboParty Lab、RoboParty |
| Robotics Institute Germany | Robotics Institute Germany、Robotics Institute Germany (RIG) |
| RWTH Aachen University | RWTH Aachen University、亚琛工大、RWTH Aachen University（亚琛工大） |
| Samsung Research | Samsung Research、Samsung Electronics、Samsung AI Center |
| Sanctuary AI | Sanctuary AI |
| Sapienza University of Rome | Sapienza University of Rome、罗马第一大学、Sapienza University of Rome（罗马第一大学） |
| Scuola Superiore Sant'Anna | Scuola Superiore Sant'Anna、Sant'Anna School of Advanced Studies |
| Seoul National University | Seoul National University、首尔大学、Seoul National University（首尔大学） |
| Sereact | Sereact |
| Shanghai Innovation Institute | Shanghai Innovation Institute、上海创智学院 |
| ShanghaiTech University | ShanghaiTech University、上海科技大学、ShanghaiTech |
| Shenyang Institute of Automation, Chinese Academy of Sciences | Shenyang Institute of Automation, Chinese Academy of Sciences、中国科学院沈阳自动化研究所、Shenyang Institute of Automation Chinese Academy of Sciences、Shenyang Institute of Automation、中科院沈阳自动化所 |
| Shenzhen Institute of Artificial Intelligence and Robotics for Society | Shenzhen Institute of Artificial Intelligence and Robotics for Society、The Shenzhen Institute of Artificial Intelligence and Robotics for Society、AIRS, CUHK-Shenzhen、深圳市人工智能与机器人研究院 |
| Shenzhen Institutes of Advanced Technology | Shenzhen Institutes of Advanced Technology、中国科学院深圳先进技术研究院、Shenzhen Institute of Advanced Technology、Shenzhen Institutes of Advanced Technology, Chinese Academy of Sciences、SIAT、中科院深圳先进院 |
| Shenzhen University of Advanced Technology | Shenzhen University of Advanced Technology、SUAT、深圳理工大学 |
| Singapore University of Technology and Design | Singapore University of Technology and Design、SUTD、Singapore University of Technology and Design（SUTD） |
| Sony AI | Sony AI、Sony Group Corporation、Sony Research、Sony Corporation |
| Sorbonne University | Sorbonne University、Sorbonne Université、ISIR, Sorbonne |
| South China University of Technology | South China University of Technology、华南理工大学、SCUT |
| Southeast University | Southeast University、东南大学 |
| Southern University of Science and Technology | Southern University of Science and Technology、南方科技大学、SUSTech、南科大 |
| Sun Yat-sen University | Sun Yat-sen University、中山大学、Sun Yat Sen University |
| Sunday Robotics | Sunday Robotics |
| Sungkyunkwan University | Sungkyunkwan University、SKKU |
| Swiss-Mile | Swiss-Mile |
| Technion – Israel Institute of Technology | Technion – Israel Institute of Technology、Technion - Israel Institute of Technology、Technion Israel Institute of Technology |
| Technology Innovation Institute | Technology Innovation Institute |
| Tel Aviv University | Tel Aviv University |
| The University of Osaka | The University of Osaka、大阪大学、University of Osaka、Osaka University、The University of Osaka（大阪大学） |
| Tohoku University | Tohoku University、日本东北大学、東北大学 |
| Tongji University | Tongji University、同济大学 |
| TU Berlin | TU Berlin、柏林工业大学、TU Berlin（柏林工业大学）、Technische Universität Berlin、Technical University of Berlin |
| TU Wien | TU Wien、Vienna University of Technology、Technische Universität Wien、维也纳工业大学 |
| Ulsan National Institute of Science and Technology | Ulsan National Institute of Science and Technology、UNIST |
| University College London | University College London、UCL、University College London（UCL） |
| University of Alberta | University of Alberta、Alberta Machine Intelligence Institute、Amii |
| University of Amsterdam | University of Amsterdam、UvA |
| University of Bonn | University of Bonn、波恩大学、University of Bonn（波恩大学） |
| University of Bristol | University of Bristol、布里斯托大学、University of Bristol（布里斯托大学） |
| University of British Columbia | University of British Columbia、UBC、University of British Columbia（UBC） |
| University of California, Davis | University of California, Davis、UC Davis |
| University of California, Irvine | University of California, Irvine、UC Irvine |
| University of California, Los Angeles | University of California, Los Angeles、University of California Los Angeles、UCLA、加州大学洛杉矶分校、RoMeLa |
| University of California, Santa Barbara | University of California, Santa Barbara、UC Santa Barbara、UCSB |
| University of California, Santa Cruz | University of California, Santa Cruz、UC Santa Cruz、UCSC |
| University of Cambridge | University of Cambridge、剑桥大学、University of Cambridge（剑桥大学） |
| University of Colorado Boulder | University of Colorado Boulder、CU Boulder |
| University of Edinburgh | University of Edinburgh、爱丁堡大学、University of Edinburgh（爱丁堡大学） |
| University of Florida | University of Florida |
| University of Freiburg | University of Freiburg、弗赖堡大学、University of Freiburg（弗赖堡大学） |
| University of Glasgow | University of Glasgow、格拉斯哥大学 |
| University of Hamburg | University of Hamburg、Universität Hamburg、TAMS, University of Hamburg |
| University of Illinois Urbana-Champaign | University of Illinois Urbana-Champaign、University of Illinois at Urbana-Champaign、UIUC、伊利诺伊大学厄巴纳香槟分校、University of Illinois Urbana-Champaign（UIUC） |
| University of Leeds | University of Leeds、利兹大学 |
| University of Manchester | University of Manchester、曼彻斯特大学 |
| University of Maryland | University of Maryland、UMD、University of Maryland（UMD） |
| University of Massachusetts Amherst | University of Massachusetts Amherst、University of Massachusetts, Amherst、UMass Amherst |
| University of Melbourne | University of Melbourne、The University of Melbourne、墨尔本大学 |
| University of Minnesota | University of Minnesota |
| University of New South Wales | UNSW Sydney、新南威尔士大学、UNSW Sydney（新南威尔士大学）、University of New South Wales、UNSW |
| University of North Carolina at Chapel Hill | University of North Carolina at Chapel Hill、UNC Chapel Hill、University of North Carolina - Chapel Hill |
| University of Notre Dame | University of Notre Dame、Notre Dame |
| University of Oxford | University of Oxford、牛津大学、University of Oxford（牛津大学） |
| University of Pisa | University of Pisa、Università di Pisa、Centro di Ricerca "Enrico Piaggio"、Centro di Ricerca “Enrico Piaggio”、Enrico Piaggio、比萨大学 |
| University of Science and Technology Beijing | University of Science and Technology Beijing、北京科技大学、USTB |
| University of Science and Technology of China | University of Science and Technology of China、USTC、中国科学技术大学 |
| University of Sheffield | University of Sheffield、谢菲尔德大学 |
| University of Southampton | University of Southampton |
| University of Southern California | University of Southern California、USC、University of Southern California（USC） |
| University of Stuttgart | University of Stuttgart、斯图加特大学、University of Stuttgart（斯图加特大学）、Universität Stuttgart |
| University of Sydney | University of Sydney、悉尼大学、University of Sydney（悉尼大学） |
| University of Texas at Dallas | University of Texas at Dallas、UT Dallas |
| University of Toronto | University of Toronto、多伦多大学、University of Toronto（多伦多大学） |
| University of Twente | University of Twente、特文特大学 |
| University of Utah | University of Utah |
| University of Virginia | University of Virginia |
| University of Waterloo | University of Waterloo |
| University of Wisconsin-Madison | University of Wisconsin-Madison、University of Wisconsin, Madison、UW-Madison |
| University of Zurich | University of Zurich、Universität Zürich、UZH、苏黎世大学 |
| Université Paris-Saclay | Université Paris-Saclay、巴黎萨克雷大学、Université Paris-Saclay（巴黎萨克雷大学） |
| Vector Institute | Vector Institute、Vector Institute for Artificial Intelligence |
| VinMotion | VinMotion、VinDynamics |
| Virginia Tech | Virginia Tech、Virginia Polytechnic Institute and State University |
| Waseda University | Waseda University、早稻田大学、Waseda University（早稻田大学） |
| Westlake University | Westlake University、西湖大学 |
| Worcester Polytechnic Institute | Worcester Polytechnic Institute、WPI |
| World Labs | World Labs |
| Woven by Toyota | Woven by Toyota、Toyota Motor Corporation |
| Xi'an Jiaotong University | Xi'an Jiaotong University、Xi’an Jiaotong University、西安交通大学、XJTU |
| Xiamen University | Xiamen University、厦门大学 |
| Xiaomi Robotics | Xiaomi Robotics、Xiaomi、Xiaomi Robotics Lab、小米、小米机器人 |
| Xidian University | Xidian University、西安电子科技大学、Xi'an University of Electronic Science and Technology |
| Yale University | Yale University、耶鲁大学 |
| Zhongguancun Academy | Zhongguancun Academy、Beijing Zhongguancun Academy、中关村学院、北京中关村学院 |
| 乐聚机器人 | 乐聚机器人、Leju、乐聚机器人（Leju）、Leju Robotics、Leju Robot |
| 云深处科技 | 云深处科技、DEEP Robotics、云深处科技（DEEP Robotics）、DeepRobotics、Deep Robotics |
| 众擎机器人 | 众擎机器人、EngineAI、众擎机器人（EngineAI）、EngineAI Robotics |
| 光轮智能 | 光轮智能、Lightwheel AI、光轮智能（Lightwheel AI） |
| 加速进化 | 加速进化、Booster Robotics、加速进化（Booster Robotics） |
| 北京星源智 | 北京星源智 |
| 原力灵机 | 原力灵机、Dexmal、原力灵机（Dexmal） |
| 国家地方共建人形机器人创新中心（上海） | 国家地方共建人形机器人创新中心（上海）、国家地方共建人形机器人创新中心、Humanoid Robot (Shanghai) Co., Ltd.、National and Local Co-Built Humanoid Robotics Innovation Center、National and Local Co-built Humanoid Robot Innovation Center、OpenLoong、Humanoid Robotics (Shanghai) Co., Ltd.、Humanoid Robotics (Shanghai) |
| 它石智航 | 它石智航、TARS、它石智航（TARS） |
| 小鹏机器人 | 小鹏机器人、XPENG Robotics、小鹏机器人（XPENG Robotics）、XPeng Robotics、XPENG、小鹏汽车 |
| 开普勒机器人 | 开普勒机器人、Kepler、开普勒机器人（Kepler） |
| 星尘智能 | 星尘智能、Astribot、星尘智能（Astribot） |
| 松延动力 | 松延动力、Noetix、松延动力（Noetix）、Noetix Robotics |
| 极佳视界 | 极佳视界、GigaAI、极佳视界（GigaAI） |
| 浙江人形机器人创新中心 | 浙江人形机器人创新中心、Zhejiang Humanoid Robot Innovation Center、Zhejiang Humanoid Robotics Innovation Center |
| 灵初智能 | 灵初智能、PsiBot、灵初智能（PsiBot） |
| 穹彻智能 | 穹彻智能、Noematrix、穹彻智能（Noematrix） |
| 魔法原子 | 魔法原子、MagicLab、魔法原子（MagicLab）、Magiclab Robotics、MagicLab Robotics |

## B / 60 分（47 家）

| 机构 | 识别别名 |
| --- | --- |
| Beijing Jiaotong University | Beijing Jiaotong University、北京交通大学 |
| Beijing University of Posts and Telecommunications | Beijing University of Posts and Telecommunications、北京邮电大学、BUPT |
| Daegu Gyeongbuk Institute of Science and Technology | DGIST、Daegu Gyeongbuk Institute of Science and Technology |
| Dalian University of Technology | Dalian University of Technology、大连理工大学 |
| Eindhoven University of Technology | Eindhoven University of Technology |
| Engineered Arts | Engineered Arts |
| Flexion（整名匹配） | Flexion |
| Generative Bionics | Generative Bionics |
| Hanyang University | Hanyang University、汉阳大学、Hanyang University（汉阳大学） |
| Hexagon Robotics | Hexagon Robotics |
| Hunan University | Hunan University、湖南大学 |
| Indian Institute of Technology Delhi | IIT Delhi、Indian Institute of Technology Delhi |
| Indian Institute of Technology Kharagpur | Indian Institute of Technology Kharagpur、IIT Kharagpur |
| Institute of Computing Technology, Chinese Academy of Sciences | Institute of Computing Technology, Chinese Academy of Sciences、中国科学院计算技术研究所、Institute of Computing Technology Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Computing Technology、Chinese Academy of Sciences Institute of Computing Technology、ICT, CAS、ICT CAS、中科院计算所、Institute of Computing Technology, CAS、Institute of Computing Technology (CAS)、Institute of Computing Technology,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Computing Technology、ICT,CAS、Institute of Computing Technology,CAS、Institute of Computing Technology(CAS)、Institute of Computing Technology (ICT), Chinese Academy of Sciences、Institute of Computing Technology (ICT), Chinese Academy of Sciences (CAS)、Institute of Computing Technology (ICT) |
| Institute of Software, Chinese Academy of Sciences | Institute of Software, Chinese Academy of Sciences、中国科学院软件研究所、Institute of Software Chinese Academy of Sciences、Chinese Academy of Sciences, Institute of Software、Chinese Academy of Sciences Institute of Software、ISCAS、中科院软件所、Institute of Software, CAS、Institute of Software (CAS)、Institute of Software,Chinese Academy of Sciences、Chinese Academy of Sciences,Institute of Software、Institute of Software,CAS、Institute of Software(CAS)、Institute of Software (ISCAS), Chinese Academy of Sciences、Institute of Software (ISCAS) |
| International Institute of Information Technology, Hyderabad | International Institute of Information Technology, Hyderabad、IIIT Hyderabad |
| Japan Advanced Institute of Science and Technology | Japan Advanced Institute of Science and Technology、JAIST |
| Mbodi AI | Mbodi AI |
| Nagoya University | Nagoya University、名古屋大学、Nagoya University（名古屋大学） |
| New Jersey Institute of Technology | New Jersey Institute of Technology、NJIT |
| Northeastern University (China) | Northeastern University (China)、Northeastern University, China、Northeastern University, Shenyang、东北大学 |
| Norwegian University of Science and Technology | NTNU、挪威科技大学、NTNU（挪威科技大学）、Norwegian University of Science and Technology |
| Ohio State University | Ohio State University |
| Ritsumeikan University | Ritsumeikan University |
| ROBOTIS | ROBOTIS |
| Shandong University | Shandong University、山东大学 |
| Shenzhen University | Shenzhen University、深圳大学 |
| Texas A&M University | Texas A&M University |
| Tianjin University | Tianjin University、天津大学 |
| ugo（整名匹配） | ugo |
| University of Birmingham | University of Birmingham、伯明翰大学、University of Birmingham（伯明翰大学） |
| University of Electronic Science and Technology of China | University of Electronic Science and Technology of China、电子科技大学、UESTC |
| University of Macau | University of Macau、澳门大学 |
| University of Nevada, Reno | University of Nevada, Reno、University of Nevada Reno、内华达大学里诺分校 |
| Université Grenoble Alpes | Université Grenoble Alpes、格勒诺布尔-阿尔卑斯大学、Université Grenoble Alpes（格勒诺布尔-阿尔卑斯大学） |
| Wandercraft | Wandercraft |
| Weave Robotics | Weave Robotics |
| Wuhan University | Wuhan University、武汉大学 |
| Yonsei University | Yonsei University、延世大学、Yonsei University（延世大学） |
| 上海机器人产业技术研究院 | 上海机器人产业技术研究院 |
| 奇瑞墨甲机器人 | 奇瑞墨甲机器人、AiMOGA、奇瑞墨甲机器人（AiMOGA） |
| 拓元智慧 | 拓元智慧 |
| 擎朗智能 | 擎朗智能、KEENON、擎朗智能（KEENON） |
| 无界动力 | 无界动力 |
| 普渡机器人 | 普渡机器人、Pudu、普渡机器人（Pudu） |
| 西湖机器人 | 西湖机器人 |
| 越疆机器人 | 越疆机器人、DOBOT、越疆机器人（DOBOT） |
