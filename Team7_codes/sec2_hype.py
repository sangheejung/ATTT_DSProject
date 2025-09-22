import numpy as np
import scipy.stats as stats
import matplotlib.pyplot as plt
from matplotlib import font_manager


class HypeCycle:
    def __init__(self, keywords: list[list[str, float]]):
        for k in keywords:
            assert type(k) == list
            assert len(k) == 2
            keyword, phase = k[0], k[1]
            assert type(keyword) == str
            assert 0.5 <= phase <= 5.5

        self.keywords = dict()
        for keyword, phase in keywords:
            self.keywords[keyword] = phase


        self.stage_boundary = {
            "end1" : 6.5,
            "end2" : 10.5,
            "end3" : 18,
            "end4" : 24,
            "end5" : 30
        }

        self.x = np.linspace(0, self.stage_boundary["end5"], 200)

        self.hype_cycle_hyperparmas = {
            "mu": (self.stage_boundary["end1"] + self.stage_boundary["end2"])/ 2,
            "sigma": 3,
            "normal_scale": 1.2,
            "growth": 0.4,
            "x0": (self.stage_boundary["end3"] + self.stage_boundary["end4"])/ 2,
            "logistic_scale": 0.1
        }

    def hype_cycle_format(self, x):
        mu = self.hype_cycle_hyperparmas["mu"]
        sigma = self.hype_cycle_hyperparmas["sigma"]
        normal_scale = self.hype_cycle_hyperparmas["normal_scale"]
        growth = self.hype_cycle_hyperparmas["growth"]
        x0 = self.hype_cycle_hyperparmas["x0"]
        logistic_scale = self.hype_cycle_hyperparmas["logistic_scale"]

        def normal_curve(x):
            return normal_scale * stats.norm.pdf(x, mu, sigma)
        def logistic_curve(x):
            return logistic_scale / (1 + np.exp(-growth * (x - x0)))
        return normal_curve(x) + logistic_curve(x)

    def plot_hype_cycle(self):
        # 글꼴 설정
        font_path = "TimesNewerRoman-Regular.otf"
        font_prop = font_manager.FontProperties(fname=font_path)

        # 기본 개형 그리기
        plt.figure(figsize=(12, 6))
        plt.title("AI technologies Hype Cycle", fontsize=25)
        plt.xlabel("Time", fontsize=16, fontproperties=font_prop)
        plt.ylabel("Expectation", fontsize=16, fontproperties=font_prop)
        plt.plot(self.x, self.hype_cycle_format(self.x), color='k', zorder=1)

        # tech point 찍기
        def map_value(stage):
            assert 0.5 <= stage <= 5.5, f"stage value : {stage}"
            boundaries = [0.] + [v for v in self.stage_boundary.values()]
            idx = int(stage - 0.5)
            return boundaries[idx] + (boundaries[idx + 1] - boundaries[idx]) * (stage - (idx + 0.5))
        for keyword, stage in self.keywords.items():
            x = map_value(stage)
            y = self.hype_cycle_format(x)
            plt.scatter(x, y, cmap="Reds", c=stage, vmin=-2, vmax=5.5, s=50, zorder=2, edgecolors='k', linewidths=1)
            if stage <= 1.89:
                plt.annotate(keyword, (x,y), textcoords="offset points", xytext=(-5, 0), ha="right")
            elif 1.89 < stage < 1.91:
                plt.annotate(keyword, (x,y), textcoords="offset points", xytext=(-5, 0), ha="right")
            elif 1.91 <= stage < 2:
                plt.annotate(keyword, (x,y), textcoords="offset points", xytext=(0, 5), ha="right")
            elif stage == 2:
                plt.annotate(keyword, (x,y), textcoords="offset points", xytext=(0, 0), ha="left", va="bottom")
            if stage > 2:
                plt.annotate(keyword, (x,y), textcoords="offset points", xytext=(5, -2), ha="left", va="center")

        # stage 구분선 그리기
        for k, v in self.stage_boundary.items():
            if k != "end5":
                plt.axvline(x=v, color='gray', linestyle='--', alpha=0.5)

        # stage 설명 text 넣기
        zones = [0.] + [v for v in self.stage_boundary.values()]
        zone_labels = [
            "Innovation\nTrigger",
            "Peak of\nInflated\nExpectations",
            "Trough of\nDisillusionment",
            "Slope of\nEnlightenment",
            "Plateau of\nProductivity"
        ]
        zone_centers = [(zones[i] + zones[i + 1]) / 2 for i in range(len(zones) - 1)]

        plt.xticks(zone_centers, zone_labels, fontproperties=font_prop)
        plt.tick_params(axis='x', which='both', length=0)
        plt.yticks([])
        plt.ylim(top=plt.gca().get_ylim()[-1]*1.2)
        plt.show()
