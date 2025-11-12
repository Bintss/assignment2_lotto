# app/lotto/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import LottoRound, LottoTicket
from django.contrib import messages

@login_required # 로그인이 필요
def home_view(request):
    """
    메인 페이지 (로또 구매)
    """
    current_round = LottoRound.objects.filter(is_drawn=False).order_by('round_number').first()

    if request.method == 'POST':
        if not current_round:
            messages.error(request, "현재 구매 가능한 회차가 없습니다.")
            return redirect('home')

        action = request.POST.get('action')
        
        if action == 'auto_buy':    #자동
            new_ticket = LottoTicket(user=request.user, round=current_round)
            new_ticket.set_auto_numbers()
            new_ticket.save()
            messages.success(request, f"자동 구매 완료! ({new_ticket.numbers})")
            
        elif action == 'manual_buy':  #수동
            try:
                numbers = [
                    int(request.POST.get('num1')), int(request.POST.get('num2')),
                    int(request.POST.get('num3')), int(request.POST.get('num4')),
                    int(request.POST.get('num5')), int(request.POST.get('num6')),
                ]
                if len(set(numbers)) != 6:
                    raise ValueError("중복된 숫자가 있거나 숫자가 부족합니다.")
                if not all(1 <= num <= 45 for num in numbers):
                    raise ValueError("숫자는 1에서 45 사이여야 합니다.")
                
                numbers.sort()
                new_ticket = LottoTicket(
                    user=request.user, 
                    round=current_round,
                    numbers=numbers,
                    is_auto=False
                )
                new_ticket.save()
                messages.success(request, f"수동 구매 완료! ({new_ticket.numbers})")
                
            except (TypeError, ValueError) as e:
                messages.error(request, f"수동 구매 실패: {str(e)}")
        
        return redirect('home')

    context = {
        'current_round': current_round,
    }
    return render(request, 'lotto/home.html', context)


@login_required # 로그인이 필요
def mypage_view(request):
    tickets = LottoTicket.objects.filter(user=request.user).order_by('-purchase_date')
    
    context = {
        'tickets': tickets,
    }
    return render(request, 'lotto/mypage.html', context)