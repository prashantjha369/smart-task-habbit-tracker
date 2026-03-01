from django.shortcuts import render, redirect, get_object_or_404
from .models import Task
from django.utils import timezone
# Create your views here.


#Dashboard View
def dashboard(request):
    tasks = Task.objects.all().order_by('-created_at')
    return render(request, 'dashboard.html', {'tasks': tasks})
    #Fetch tasks Order by latest Send to template

def add_task(request):
    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        priority = request.POST.get('priority')

        Task.objects.create(
            user=request.user,   # ✅ ADD THIS
            title=title,
            description=description,
            priority=priority
        )

        return redirect('dashboard')

    return render(request, 'add_task.html')

#Edit task update
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    if request.method == "POST":
        task.title = request.POST.get('title')
        task.description = request.POST.get('description')
        task.priority = request.POST.get('priority')
        task.save()
        return redirect('dashboard')

    return render(request, 'edit_task.html', {'task': task})

#Delete Task
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    return redirect('dashboard')

def complete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)

    # Mark as completed
    task.completed = True
    task.completed_at = timezone.now()
    task.save()
    
    # Initialize stack if not exists
    if 'completed_stack' not in request.session:
        request.session['completed_stack'] = []
        # stack =[]

    # Push task_id to stack
    stack = request.session['completed_stack']
    stack.append(task.id)
    request.session['completed_stack'] = stack
    return redirect('dashboard')

def undo_task(request):
    stack = request.session.get('completed_stack', [])
    #[1,2]
    if stack:
        last_task_id = stack.pop()  # POP operation =2
        #stack=[1]
        task = get_object_or_404(Task, id=last_task_id)
        task.completed = False
        task.completed_at = None
        task.save()

        request.session['completed_stack'] = stack  #stack=[1]

    return redirect('dashboard')