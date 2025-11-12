# app/lotto/models.py

from django.db import models
from django.conf import settings
import random

class LottoRound(models.Model):
    round_number = models.IntegerField(unique=True, verbose_name="회차 번호")
    draw_date = models.DateTimeField(null=True, blank=True, verbose_name="추첨일")
    is_drawn = models.BooleanField(default=False, verbose_name="추첨 완료 여부")
    
    def __str__(self):
        return f"{self.round_number}회차"

class WinningNumbers(models.Model):
    round = models.OneToOneField(LottoRound, on_delete=models.CASCADE, primary_key=True, verbose_name="회차")
    numbers = models.JSONField(verbose_name="당첨 번호 6개", null=True, blank=True)
    bonus_number = models.IntegerField(verbose_name="보너스 번호", null=True, blank=True)

    def __str__(self):
        return f"{self.round} - {self.numbers} (보너스: {self.bonus_number})"

class LottoTicket(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name="구매자")
    round = models.ForeignKey(LottoRound, on_delete=models.CASCADE, verbose_name="회차")
    numbers = models.JSONField(verbose_name="선택 번호 6개")
    is_auto = models.BooleanField(default=False, verbose_name="자동 구매 여부")
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name="구매일")
    
    rank = models.IntegerField(default=0, verbose_name="당첨 등수")

    def __str__(self):
        return f"{self.user.username} - {self.round} - {self.numbers}"
    
    def set_auto_numbers(self):
        numbers = random.sample(range(1, 46), 6)
        numbers.sort()
        self.numbers = numbers
        self.is_auto = True

    def calculate_rank(self, winning_nums, bonus_num):
        my_nums = set(self.numbers)
        win_nums = set(winning_nums)
        
        match_count = len(my_nums.intersection(win_nums))
        has_bonus = bonus_num in my_nums
        
        rank = 0
        if match_count == 6:
            rank = 1
        elif match_count == 5 and has_bonus:
            rank = 2
        elif match_count == 5:
            rank = 3
        elif match_count == 4:
            rank = 4
        elif match_count == 3:
            rank = 5
        
        self.rank = rank