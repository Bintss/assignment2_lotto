# app/lotto/admin.py

from django.contrib import admin
from .models import LottoRound, WinningNumbers, LottoTicket
import random

class WinningNumbersInline(admin.StackedInline):
    model = WinningNumbers
    extra = 0 
    verbose_name_plural = '당첨 번호 (추첨 완료 시 자동 생성됨)'

@admin.register(LottoRound)
class LottoRoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'is_drawn', 'draw_date')
    list_filter = ('is_drawn',)
    search_fields = ('round_number',)
    inlines = [WinningNumbersInline]
    
    actions = ['run_lotto_draw']

    def run_lotto_draw(self, request, queryset):
        for round_obj in queryset:
            if round_obj.is_drawn:
                self.message_user(request, f"{round_obj.round_number}회차 - 이미 추첨이 완료되었습니다.", 'warning')
                continue
            
            win_nums = random.sample(range(1, 46), 6)
            win_nums.sort()
            remaining_nums = list(set(range(1, 46)) - set(win_nums))
            bonus_num = random.choice(remaining_nums)
            
            try:
                winning_obj = round_obj.winningnumbers 
            except WinningNumbers.DoesNotExist:
                winning_obj = WinningNumbers(round=round_obj)

            winning_obj.numbers = win_nums
            winning_obj.bonus_number = bonus_num
            winning_obj.save()
            
            tickets_to_update = list(LottoTicket.objects.filter(round=round_obj))
            
            for ticket in tickets_to_update:
                ticket.calculate_rank(win_nums, bonus_num)
            
            if tickets_to_update:
                LottoTicket.objects.bulk_update(tickets_to_update, ['rank'])
            
            round_obj.is_drawn = True
            round_obj.save()
            
            msg = f"{round_obj.round_number}회차 추첨 완료. (당첨: {win_nums}, 보너스: {bonus_num}). {len(tickets_to_update)}개 티켓 등수 업데이트 완료."
            self.message_user(request, msg, 'success')

    run_lotto_draw.short_description = "선택된 회차 로또 추첨 실행"

@admin.register(LottoTicket)
class LottoTicketAdmin(admin.ModelAdmin):
    list_display = ('user', 'round', 'numbers', 'rank', 'purchase_date')
    list_filter = ('round', 'rank', 'user')
    search_fields = ('user__username', 'round__round_number')
    
    readonly_fields = ('rank',)