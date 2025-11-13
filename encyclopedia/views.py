from django.shortcuts import render, redirect
from django.http import Http404
from django import forms
import random
from . import util
import markdown2


class NewPageForm(forms.Form):
    title = forms.CharField(label="Title", widget=forms.TextInput(attrs={'class': 'form-control'}))
    content = forms.CharField(label="Content", widget=forms.Textarea(attrs={'class': 'form-control'}))


def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

# Ensure "Paul Victor" is always in the list
    if "Paul Victor" not in entries:
        entries.append("Paul Victor")

    return render(request, "encyclopedia/index.html", {
        "entries": sorted(entries)  # Keep entries sorted alphabetically
    })

def entry(request, title):
    content = util.get_entry(title)
    if content is None:
        raise Http404("Page not found")
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": markdown2.markdown(content)
    })


def search(request):
    query = request.GET.get('q', '')
    if util.get_entry(query):
        return redirect("entry", title=query)
    results = [entry for entry in util.list_entries() if query.lower() in entry.lower()]
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })


def new_page(request):
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]
            if util.get_entry(title):
                return render(request, "encyclopedia/new.html", {
                    "form": form,
                    "error": "A page with this title already exists."
                })
            util.save_entry(title, content)
            return redirect("entry", title=title)
    return render(request, "encyclopedia/new.html", {"form": NewPageForm()})


def edit_page(request, title):
    content = util.get_entry(title)
    if content is None:
        raise Http404("Page not found")
    
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            util.save_entry(title, form.cleaned_data["content"])
            return redirect("entry", title=title)
    else:
        form = NewPageForm(initial={"title": title, "content": content})

    return render(request, "encyclopedia/edit.html", {"form": form, "title": title})


def random_page(request):
    entries = util.list_entries()
    if entries:
        return redirect("entry", title=random.choice(entries))
    return redirect("index")
