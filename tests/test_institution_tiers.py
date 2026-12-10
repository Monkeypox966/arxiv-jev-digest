import pytest

from arxiv_digest.config import RankingSettings
from arxiv_digest.ranking import manual_matches


@pytest.mark.parametrize(
    ("institution", "expected"),
    [
        ("Beihang University", 0.8),
        ("BUAA", 0.8),
        ("北京航空航天大学", 0.8),
        ("Southern University of Science and Technology", 0.8),
        ("Hong Kong University of Science and Technology", 1),
        ("HKUST (Guangzhou)", 0.8),
        ("HKUST(GZ)", 0.8),
        ("香港科技大学广州校区", 0.8),
        ("香港科技大学（广州）", 0.8),
        ("Chinese University of Hong Kong", 1),
        ("CUHK-Shenzhen", 0.8),
        ("CUHK (SZ)", 0.8),
        ("The Chinese University of Hong Kong,Shenzhen", 0.8),
        ("The Chinese University of Hong Kong, Shenzhen", 0.8),
        ("中国科学院自动化研究所", 1),
        ("中国科学院计算技术研究所", 0.6),
        ("Institute of Computing Technology, Chinese Academy of Sciences", 0.6),
        ("Chinese Academy of Sciences, Institute of Software", 0.6),
        ("Chinese Academy of Sciences", 0.8),
        ("Harvard University", 0.8),
        ("Kempner Institute for the Study of Natural and Artificial Intelligence", 0.8),
        ("UCLA", 0.8),
        ("ShanghaiTech University", 0.8),
        ("University of California, San Diego", 1),
        ("Simon Fraser University", 1),
        ("Amazon FAR (Frontier AI & Robotics)", 1),
        ("Amazon Frontier AI & Robotics", 1),
        ("Amazon, Seattle, USA", 0.8),
        ("Horizon Robotics", 1),
        ("D-Robotics", 1),
        ("ByteDance Seed", 1),
        ("Tencent Robotics X", 1),
        ("Beijing Institute for General Artificial Intelligence (BIGAI)", 1),
        ("State Key Laboratory of General Artificial Intelligence, BIGAI", 1),
        ("Shanghai Qi Zhi Institute", 1),
        ("Shanghai Innovation Institute", 0.8),
        ("University of Notre Dame", 0.8),
        ("Oregon State University", 0.8),
        ("TU Wien", 0.8),
        ("Università di Pisa", 0.8),
        ("University of Twente", 0.8),
        ("Shenzhen University of Advanced Technology", 0.8),
        ("Shenzhen University", 0.6),
        ("ROBOTIS", 0.6),
        ("Technical University of Munich", 1),
        ("KAIST", 1),
        ("NUS", 1),
        ("NTU", 1),
        ("RobotEra", 1),
        ("Galaxea", 1),
        ("Spirit.AI", 1),
        ("FieldAI", 0.8),
        ("Humanoid Robot (Shanghai) Co., Ltd.", 0.8),
        ("Humanoid Robotics (Shanghai) Co., Ltd.", 0.8),
        ("Huazhong University of Science & Technology", 0.8),
        ("Korea Advanced Institute of Science & Technology (KAIST)", 1),
        ("Institute of Computing Technology (ICT), Chinese Academy of Sciences (CAS)", 0.6),
        ("University of Virginia", 0.8),
        ("University of Amsterdam", 0.8),
        ("ETRI (Electronics and Telecommunications Research Institute)", 0.8),
        ("Idiap Research Institute", 0.8),
        ("DEVCOM Army Research Laboratory", 0.8),
        ("New Jersey Institute of Technology", 0.6),
        ("Texas A&M University", 0.6),
        ("AgiBot", 1),
        ("Agility Robotics", 1),
        ("Apptronik", 1),
        ("1X Technologies", 1),
        ("UBTECH", 1),
        ("AI2 Robotics", 0.8),
        ("AI^2 Robotics", 0.8),
        ("University of Wisconsin--Madison", 0.8),
        ("Ai2", 1),
        ("IIT Delhi", 0.6),
        ("Indian Institute of Technology Delhi", 0.6),
        ("Italian Institute of Technology", 1),
        ("Istituto Italiano di Tecnologia (IIT)", 1),
        ("Technische Universität Darmstadt", 1),
        ("Technische Universit¨ at Darmstadt", 1),
        ("King’s College London", 0.8),
        ("Google, Mountain View, CA", 1),
        ("Meta, Menlo Park, CA", 1),
        ("Apple, Cupertino, CA", 0.8),
        ("东北大学", 0.6),
        ("Tohoku University", 0.8),
        ("日本东北大学", 0.8),
        ("Physical Intelligence（π）", 1),
        ("Hong Kong University of Science and Technology (Guangzhou) (HKUST)", 0.8),
        ("The Chinese University of Hong Kong, Shenzhen (CUHK)", 0.8),
        ("Figure AI, Inc.", 1),
        ("Physical Intelligence, San Francisco, USA", 1),
        ("Humanoid, London, UK", 0.8),
        ("Intrinsic, Mountain View, USA", 0.8),
        ("FAIR at Meta", 1),
        ("Flexion", 0.8),
        ("Flexion Robotics AG", 0.8),
        ("Shenzhen Loop Area Institute", 0.8),
        ("SLAI", 0.8),
        ("河套学院", 0.8),
        ("WorldEngine AI", 0.8),
        ("Sichuan University", 0.8),
        ("University of Trento", 0.8),
        ("Instituto Superior Técnico", 0.8),
        ("ISR-Lisboa", 0.8),
        ("Singapore Management University", 0.8),
        ("National Cheng Kung University", 0.8),
        ("NCKU", 0.8),
        ("VinUniversity", 0.8),
        ("VinRobotics", 0.8),
        ("AIT Austrian Institute of Technology", 0.8),
        ("Honor Robotics Team", 0.8),
    ],
)
def test_supplied_institution_tiers_and_qualified_subunits(institution, expected):
    matches = manual_matches(institution, RankingSettings())
    assert max((match.score for match in matches), default=None) == expected


def test_explicit_parent_and_branch_collaboration_keeps_both_institutions():
    value = "CUHK and The Chinese University of Hong Kong, Shenzhen"
    matches = manual_matches(value, RankingSettings())
    assert {item.rule for item in matches} == {
        "Chinese University of Hong Kong",
        "Chinese University of Hong Kong, Shenzhen",
    }
    assert max(item.score for item in matches) == 1


@pytest.mark.parametrize(
    "institution",
    [
        "Humanoid Robotics Laboratory, Example University",
        "Intrinsic Motivation Laboratory, Example University",
        "Flexion Control Laboratory, Example University",
        "National Timber University (NTU)",
        "Physical Intelligence Lab, Example University",
        "Figure AI Research Laboratory, Example University",
        "Humanoid Robotics, London, UK",
        "Meta-Learning Laboratory, Example University",
        "Google Scholar Indexing Lab, Example University",
        "Amazon Basin Ecology Lab, Example University",
        "Apple Orchard Robotics Lab, Example University",
    ],
)
def test_generic_research_words_are_not_confused_with_company_names(institution):
    assert not manual_matches(institution, RankingSettings())


def test_parenthesized_ntu_for_national_taiwan_university_never_matches_nanyang():
    matches = manual_matches("National Taiwan University (NTU)", RankingSettings())
    assert [m.rule for m in matches] == ["National Taiwan University"]
    assert matches[0].score == 0.8


def test_each_declared_alias_resolves_to_its_own_score_without_higher_score_collision():
    settings = RankingSettings()
    for rule in settings.institutions:
        for alias in (rule.name, *rule.aliases):
            matched = manual_matches(alias, settings)
            assert max((item.score for item in matched), default=None) == rule.score, (
                rule.name,
                alias,
            )
